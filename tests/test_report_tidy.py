import json
import re
from pathlib import Path

import pytest

from ant_pr_review import cli
from ant_pr_review.store import Store
from ant_pr_review.ui import ScriptedIO
from ant_pr_review.workspace import list_runs

LOCALES = Path(__file__).resolve().parents[1] / "src" / "ant_pr_review" / "locales"
DASHES = re.compile(r"[—–―]")


# @S-review-matrix-037
@pytest.mark.parametrize("raw, want", [
    ("警示（不否決）", "警示 (不否決)"),
    ("| 嚴重事實錯誤（幻覺） |", "| 嚴重事實錯誤 (幻覺) |"),
    ("分享（Share）— 別人的文章", "分享 (Share)，別人的文章"),
    ("2020–2025 年", "2020-2025 年"),
    ("| a | — |", "| a | - |"),
    ("—", "-"),
    ("▋重點", "重點"),
    ("（ 說明 ）、（甲）（乙）", "(說明)、(甲)(乙)"),
    ("見附件（三）。", "見附件 (三)。"),
    ("**（重要）**內容", "**(重要)**內容"),
    ("A — B", "A, B"),
    ("— 開頭", "開頭"),
    ("結尾 —", "結尾"),
    ("比較「原文」（說明）", "比較「原文」(說明)"),
    ("「引文」— 說明", "「引文」，說明"),
    ("網址（https://x.example/a）在此", "網址 (https://x.example/a) 在此"),
])
def test_tidy_parentheses_and_dashes(raw, want):
    from ant_pr_review.tidy import tidy
    assert tidy(raw) == want
    assert tidy(want) == want


# @S-review-matrix-037
@pytest.mark.parametrize("kept, gap", [
    ("「原文（括號）——引述」", ""),       # an opening quote needs no space before it
    ("“他說（大意）—好”", ""),
    ("`a（b）—c`", " "),                   # code and a URL do
    ("```\n代碼（x）— y\n```", " "),
    ("https://x.example/a(b)", " "),
])
def test_tidy_leaves_quotes_code_and_urls(kept, gap):
    from ant_pr_review.tidy import tidy
    assert tidy(kept) == kept
    assert tidy("前文（甲）" + kept) == "前文 (甲)" + gap + kept


# @S-review-matrix-038
def test_locales_hold_no_full_width_parentheses_or_dashes():
    from ant_pr_review.tidy import tidy
    bad = []
    for f in sorted(LOCALES.glob("*.json")):
        for k, v in json.loads(f.read_text(encoding="utf-8")).items():
            if re.search(r"[（）]", v) or DASHES.search(v) or tidy(v) != v:
                bad.append(f"{f.name}:{k}: {v}")
    assert not bad, "\n".join(bad[:20]) + f"\n... {len(bad)} in all"


# @S-review-matrix-039
def test_every_system_prompt_asks_for_plain_words_and_half_width_parentheses():
    import inspect
    from ant_pr_review import prompts
    rules = prompts.SHARED_RULES.format(lang_name="Traditional Chinese as used in Taiwan")
    for want in ("stock phrase", "no dashes", "a claim nobody made", "triad", "rhetorical questions",
                 "half-width parentheses with one space outside", "keeps the article's punctuation"):
        assert want in rules, want
    builders = [n for n in dir(prompts) if n.endswith("_system")]
    assert len(builders) >= 15, builders
    lacking = [n for n in builders if "SHARED_RULES" not in inspect.getsource(getattr(prompts, n))]
    assert not lacking, lacking


# ---- every evaluation report goes through the fix-up; the user's text does not ----------
MARK = "（註）— 尾"
EVENT = "Three customers say the March batch of the heater overheated on 28 October."


def _inject(monkeypatch):
    """Model text with full-width parentheses and a dash in every free-text string."""
    from ant_pr_review.backends.fake import FakeBackend
    real = FakeBackend.run

    def add(v):
        if isinstance(v, dict):
            return {k: add(x) for k, x in v.items()}
        if isinstance(v, list):
            return [add(x) for x in v]
        if isinstance(v, str) and " " in v.strip() and len(v) > 12 and "\n" not in v:
            return v + MARK
        return v

    def run(self, model, **kw):
        res = real(self, model, **kw)
        res.data = add(res.data)
        return res
    monkeypatch.setattr(FakeBackend, "run", run)


EVAL = re.compile(r"^(08-report\.v\d+(\.\w+)?\.md|crisis\.md|.*/(T|TH|O)\.md)$")
USER = re.compile(r"^(09-plans/(A|B|C-kit)\.md|08-drafts/.*\.md|10-final\.md)$")


# @S-review-matrix-037
@pytest.mark.parametrize("purpose", ["audit", "crisis"])
def test_every_evaluation_report_is_tidied(tmp_path, monkeypatch, purpose):
    from ant_pr_review.tidy import tidy
    _inject(monkeypatch)
    store = Store(tmp_path / "home")
    cli.main(["new", "--yes", "--backend", "fake", "--models", "opus,sonnet", "--lang", "zh-TW",
              "--purpose", purpose, "--target", EVENT, "--no-render"],
             io=ScriptedIO(), store=store)
    run = list_runs(store.runs_dir)[-1]
    files = {str(p.relative_to(run.root)): p.read_text(encoding="utf-8")
             for p in run.root.rglob("*.md")}
    evals = {k: v for k, v in files.items() if EVAL.match(k)}
    assert evals, sorted(files)
    assert any("(註)" in v for v in evals.values()), "the injected text never reached a report"
    from ant_pr_review.tidy import SHIELD
    for name, text in evals.items():
        assert tidy(text) == text, name
        view = SHIELD.sub(" ", text)      # quotes, code and URLs keep their own marks
        assert not re.search(r"[（）—–―]", view), (name, re.findall(r".{20}[（）—–―].{5}", view)[:3])
    # the revised article and the kit are text to publish: they keep their own punctuation
    kept = [k for k, v in files.items() if USER.match(k) and MARK in v]
    assert "09-plans/C-kit.md" in kept, sorted(files)
    if purpose == "audit":
        assert "09-plans/A.md" in kept, sorted(files)
