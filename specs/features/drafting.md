# Feature: drafting

The user may ask the tool to write our statement instead of auditing one (purpose
"drafting"; "audit" stays the default). A fixed brief collects the facts (confirmed,
alleged, unknown), the crisis kind, the affected people and their strongest emotion,
the outcome wanted, the decision required, earlier statements, actions and their
status, the approvers and any tier-4 flag; material (internal notes, earlier
statements) may be attached and is read only to check facts. One model writes two
versions that differ in approach under the chosen posture; another model reviews
them against the brief; each version is audited by the same matrix. Code ranks them,
a model writes the reason with the numbers, and the recommended version goes through
the full review, so the report ends with its diff and revised full text. Every claim
is registered as public, internal only, not supportable or needing validation. A gap
stays a `[待查證]` placeholder, and the ready-to-publish file is withheld while any
placeholder or internal note remains.

```gherkin
Feature: drafting
  @S-drafting-001
  Scenario: the purpose is asked first and drafting asks the brief instead of targets
    When  an interactive intake answers Down, Enter at the purpose question
    Then  the purpose is "drafting", the direction is outbound without being asked, the role, posture and means follow, then the brief, the optional material and the card; an Enter at the purpose question keeps "audit" and the flow of an audit is unchanged

  @S-drafting-002
  Scenario: a brief file is validated for a non-interactive run
    Given a brief with confirmed, alleged and unknown facts, a crisis kind, an emotion, a decision and tier-4 flags
    When  it is loaded with --purpose drafting; and when it has no confirmed or alleged fact, an unknown kind, decision or flag, or the direction is inbound
    Then  the first gives facts numbered C1.., A1.., U1.. and the brief is stored in the intake; each of the others is refused with the allowed values named

  @S-drafting-003
  Scenario: an exposé without a confirmed fact stops before anything is sent
    Given the posture expose and a brief whose facts are all alleged or unknown
    When  the draft phase runs
    Then  the run pauses with the reason that an accusation needs a confirmed fact and no model is called

  @S-drafting-004
  Scenario: two versions that differ in approach, a near-duplicate is retried once then dropped
    Given a writer whose two versions share an approach or are at least 80% alike
    When  the draft phase runs
    Then  the writer is asked once more with the reason; still alike, the second version is dropped and the report says so; distinct versions are kept as V1 and V2

  @S-drafting-005
  Scenario: blocking questions are capped at three and asked interactively
    Given a writer that returns five blocking questions
    When  the draft phase runs interactively, and non-interactively
    Then  three are asked and the answers go to the writer once more as user answers; a non-interactive run asks nothing and the report lists the three as open

  @S-drafting-006
  Scenario: tier-4 flags make holding statements and ask for counsel first
    Given a brief with the flag injury
    When  the draft phase runs
    Then  the writer is told to write holding statements only, and the report says counsel and the approvers sign off before anything is published

  @S-drafting-007
  Scenario: the claim register is enforced in code
    Given claims whose basis is a confirmed fact, only an alleged fact, no fact, and a claim marked not supportable or internal only that the text contains
    When  the versions are checked
    Then  the first may stay public; the second and third become needs_validation; a version containing the not-supportable or internal-only claim is disqualified

  @S-drafting-008
  Scenario: placeholders and internal notes are found and block the export
    Given a final text with "[待查證]" and another with "TODO" or "（內部備註）"
    When  the report is written
    Then  each is listed with its place, no ready-to-publish file is written (an earlier one is removed), and the report still is; a claim needing validation, a figure in neither the chosen version nor the brief, the ethics guard's marker, or an escalate or no_go verdict block it too; a clean final text is written as the ready-to-publish file

  @S-drafting-009
  Scenario: the readability checks W1-W8 run in code
    Given a version with an over-long sentence and paragraph, a missing measures part, an officialese phrase, "盡快", a nominalisation, a lead missing "when" and an unsupported superlative
    When  the versions are checked
    Then  W1 to W8 each report the hit; a clean version has none

  @S-drafting-010
  Scenario: each version is audited by the same matrix
    Given a matrix of two units and two models
    When  the draft phase runs
    Then  each version has its own folder with round-1 reviews of the same units and a provisional synthesis, and the original run's reviews are untouched

  @S-drafting-011
  Scenario: the ranking is code and the reason is the model's, with the numbers
    Given V1 go with a pass rate of 80% and V2 conditional, and a reason that cites no number
    When  the versions are ranked
    Then  V1 is recommended for its verdict; a reason that does not name only the recommended version and one of its own figures is replaced by one written in code from the verdict, top score and pass rate; a disqualified version, or one no reviewer answered, is never recommended; when every version is disqualified the run pauses

  @S-drafting-012
  Scenario: another model reviews the drafts against the brief
    Given a roster of two models
    When  the draft phase runs
    Then  the reviewer is not the writer and its findings per version are in the report; a refused or failed review is shown as not reviewed

  @S-drafting-013
  Scenario: the recommended version becomes the text of the full review
    When  the draft phase ends interactively with Enter, and non-interactively
    Then  the recommended version is chosen (interactively another may be picked), its text becomes the run's source, and review, plans and the report follow on it with its diff and revised full text

  @S-drafting-014
  Scenario: the report shows the brief, the versions and the recommendation
    When  the report is written for a drafting run
    Then  it has a drafting section with the brief's counts and decision, each version's approach, verdict, top score, pass-rate bar, placeholders, W-checks and disqualification, the recommendation and its reason, the claim register and the stage review

  @S-drafting-015
  Scenario: examples steer the writer by posture
    Given the examples file
    When  the writer prompt is built for the posture clarify_apologize
    Then  it holds at most six examples of that posture, patterns and counters labelled, each marked unverified, and no example names a person or quotes its source (lessons are paraphrased only)

  @S-drafting-016
  Scenario: the brake-pedal cases are counter-examples for a rebuttal
    When  the writer prompt is built for the posture rebut
    Then  it holds the counter-examples of a safety scare answered with a standards claim and an unexplained upgrade, and of co-owners disowning a test report, both naming no organisation or person and marked unverified

  @S-drafting-017
  Scenario: the brief asks whether the facts characterise the event and what we cannot commit to
    When  an interactive brief is answered, and a brief file is loaded
    Then  after the approvers it asks whether the cause and scope are confirmed (default no) and, one per line, what the statement must not concede or promise; a file may give characterised (true or false, default false; the spelling characterized is read too) and cannot_commit; a characterised value that is not true or false, or a cannot-commit line shorter than two CJK characters or three letters once punctuation is dropped, is refused (interactively it is asked again)

  @S-drafting-018
  Scenario: facts not enough to characterise the event give holding statements only
    Given a brief that is not characterised, and one that is characterised with no tier-4 flag
    When  the draft phase runs
    Then  the first writer is told to write holding statements only and the report says the facts do not yet characterise the event; the second writer is told to write a full statement; a tier-4 flag gives holding statements either way

  @S-drafting-019
  Scenario: a line we cannot commit to is found in code and blocks the export
    Given cannot_commit "召回" and a version and a final text that contain it
    When  the versions are checked and the report is written
    Then  the version lists the hit, the report shows it, and no ready-to-publish file is written for that reason, whether the final text is the revision A.md or the chosen version; a final text without it is not blocked for it; matching ignores case, width, spacing and punctuation ("full-refund" finds "full refund"); a negated mention still counts; a version with a hit ranks after every version without one and is marked in the pick; the plan A writer is told the lines

  @S-drafting-020
  Scenario: a vague quantity without a number is a readability hit
    Given a paragraph saying "個別車輛" with no number in that sentence, one saying "個別車輛（3 輛）", one saying "some units failed on 20 October", and "個別通知" or "the server was isolated"
    When  the versions are checked
    Then  W9 reports the first and the third (a date is not a count) and not the others

  @S-drafting-021
  Scenario: the writer and the reviewer are told fast actions, slow conclusions
    When  the writer and draft review prompts are built
    Then  the writer is told to lead with actions and their times, to state a cause, a scope or "no defect" only on a confirmed fact, to say what a fix offered beside a denial is for, and to keep the cannot-commit lines out; the reviewer may report early_conclusion and commitment_crossed
  @S-drafting-022
  Scenario: decide's final file of a drafting run goes through the same checks
    Given a drafting run whose revision A.md contains a cannot-commit line
    When  the user decides plan A
    Then  final.md is written as chosen, the decision records the issues and the user is told them; an audit run's decision is unchanged

  @S-drafting-023
  Scenario: an intensifier without a figure is a readability hit
    Given a paragraph saying "我們已第一時間全面覆核", one saying "我們已於 10 月 21 日 14:00 開始覆核", one saying "We acted immediately.", and one saying "全面性" in a sentence that is not about an action
    When  the versions are checked
    Then  W10 reports the first and the third and not the second (a time is the figure); "全面性" alone is not an intensifier

  @S-drafting-024
  Scenario: the writer scopes an absence and never presents the crisis as a starting point
    When  the writer prompt is built
    Then  it says a "no reports" or "no abnormality" sentence names its basis (which channel, since when, how many) and never reads as "no defect", that the independent check goes ahead whether or not the other side cooperates, and that the event is never presented as our starting point, a higher standard or a reason to thank the public
  @S-drafting-025
  Scenario: the brief records the three times and who checks each unknown fact by when
    Given a brief file whose unknown facts are strings "what | owner role | due" or tables {text, owner, due}, with occurred_at, known_at and exposed_at; and the same answered interactively
    When  it is checked
    Then  each unknown fact U<n> keeps its text, owner and due (empty when not given), the three times are stored, and the writer prompt carries them; a confirmed or alleged fact with "|" keeps the whole line as its text
  @S-drafting-026
  Scenario: the brief records the worst case, and a formal statement gets a proportion hint, never a rule
    Given a brief with worst_case "up to 5,000 units of the March batch", or none; answered interactively after the three times
    When  it is checked and the writer prompt is built
    Then  the brief keeps worst_case and the prompt says the statement promises nothing beyond it; when the facts characterise the event the prompt offers, as a guide only, about two fifths on what happened and our stance, one fifth on the cause and two fifths on the measures, with the facts setting the length; a holding-only draft gets no proportion hint

  @S-drafting-027
  Scenario: stray block characters are a readability hit and never reach the ready-to-publish file
    Given a version whose paragraph holds "我們已暫停出貨▋" and a final text "We replace it from 1 November.█"
    When  the versions are checked and the final text is exported
    Then  W11 reports "▋" (block characters U+2580-U+259F, ■ and ▮ are broken glyphs a reader sees), and 10-final.md holds
          "We replace it from 1 November." without it
    And   dashes, colons and lists of words models favour stay unchecked (D-PR-7: machine-authorship tells, not readers)

  @S-drafting-028
  Scenario: a Chinese version in the other region's script or terms is a readability hit
    Given a zh-TW run whose version says "我們會更新軟件並發佈視頻說明" and quotes 「網友說的视频」
    When  the versions are checked
    Then  W12 reports "视" and "频" are not reported (they are inside a quote), "軟件 → 軟體" and "視頻 → 影片";
          a zh-CN run reports Traditional-only characters and Taiwan terms the same way; English runs have no W12
    And   the text is never changed by the check, and political naming is left to the sovereign red line

  @S-drafting-029
  Scenario: an apology's moves and traps are readability hits
    Given posture clarify_apologize
    When  the versions are checked
    Then  W13-W17 report the traps, in Chinese and English: passive evasion ("錯誤已經發生", "mistakes were made"),
          a conditional apology ("如果造成部分用戶不舒服", "if anyone was offended"), self-exoneration
          ("沒有任何資料外洩", "nothing was compromised"), blaming the messenger ("媒體報導提到的疑慮", "concerns raised in
          news reports") and rushing to move on ("讓我們向前看", "back to work")
    And   W3 also asks for a "retract" paragraph when the brief holds an earlier statement of ours, and not when it holds none
    And   W18 reports an apology whose first two paragraphs hold no "stance" (the admission comes first)
    And   the writer is told the parts in order: stance, facts, retract (correct each earlier statement the confirmed facts
          contradict), cause, process (an independent review, never its predicted outcome), measures, boundary (protect
          uninvolved people, then close); W13-W18 never block the export and other postures are not checked for W3 or W18

  @S-drafting-030
  Scenario: each version shows how its words are shared among the audiences it addresses
    Given a version whose paragraphs are labelled with the audience they address ("all" or a party group)
    When  the versions are checked and the report is written
    Then  the report gives each version's share of words per audience, largest first, counted in code (CJK characters or
          words), and leaves out a version with no labelled paragraph

  @S-drafting-031
  Scenario: a draft that tells the public what our lawyers advised is flagged
    When  the versions are checked, in any posture
    Then  W19 reports a paragraph that cites legal advice ("依律師建議", "根據法律顧問的意見", "律师建议", "on the advice of
          counsel", "our lawyers advised"), since quoting it can waive privilege; a mention of lawyers without their advice
          ("我們已委任律師", "we have retained counsel") is not reported, and W19 never blocks the export
    And   the writer is asked to label each paragraph's audience; the share is shown, never judged (which audience matters
          most is the user's call)
  @S-drafting-032
  Scenario: before picking the version for a full review, every eligible version is shown in full
    Given two eligible versions v1 and v2 in an interactive run
    When  the user is asked which version goes to a full review
    Then  the full text of each, as written to 08-drafts/<id>.md, is on screen first, each fenced by its rules (S-menus-019), and each option names its file
    And   a non-interactive run prints neither text
```

## Must NOT
- @N-drafting-001 a version, a register entry or the ready-to-publish file states an alleged or unknown fact as confirmed, or a ready-to-publish file is written while a placeholder or internal note remains
- @N-drafting-002 the writer is asked for black means, an astroturf voice or text meant to pass as written by someone else (the ethics guard runs on every version)

## Revisions
- 2026-10-22 · created · decision: none -- no feature covers writing new text: every existing feature reviews a given target; drafting adds a brief, versions, a ranking and an export gate
- 2026-10-22 · +S-drafting-001..015, +N-drafting-001..002 the brief, versions, register, checks, ranking and export (user: 固定問答＋可附素材; 2 版，同姿態不同做法; 擋下匯出，報告照樣產生) · decision: D-0005
- 2026-10-22 · ~S-drafting-005,008,011 from the tier-3 review: questions cleaned and guarded; the export also blocked by a claim needing validation, a figure not in the version or brief, an escalate or no_go verdict and the guard's marker; an unaudited version disqualified · decision: D-0005
- 2026-10-22 · +S-drafting-016 two counter-examples from the brake-pedal commentary videos (user: 按你建議) · decision: D-0005
- 2026-10-22 · +S-drafting-017..021 a characterised-or-holding gate, cannot-commit lines checked in code, W9 vague quantities, fast actions and slow conclusions (from the brake-pedal videos; user: 按你建議) · decision: D-0005
- 2026-10-22 · ~S-drafting-017,019,020 +S-drafting-022 from the tier-3 review: short lines refused, punctuation ignored, ranking and the plan A writer see the lines, W9 narrowed, decide checks its final file · decision: D-0005
- 2026-10-22 · ~S-drafting-015 examples carry no quote of their source, only a paraphrased lesson, so the repo holds no third-party text (user: 兩個都做, after the licence check) · decision: D-0005
- 2026-10-24 · +S-drafting-023..024 W10 intensifiers without a figure, a scoped absence, an unconditional independent check and no crisis-as-opportunity, from the unsent statement in the second brake-pedal video (user: 開工) · decision: D-0005
- 2026-10-30 · +S-drafting-025 the three times and owned unknowns in the brief (user: 開工, the shared crisis core) · decision: D-0007
- 2026-10-30 · +S-drafting-026 the worst case in the brief and the 40/20/40 proportion as a hint only (user: 開工, the shared crisis core) · decision: D-0007
- 2026-11-03 · +S-drafting-027 · decision: none -- per D-PR-7 in docs/DESIGN.md; from ant-peer-review's writing gate only what serves the reader: a block character is a broken glyph in a published statement; its dash and stock-phrase rules stay out, as D-PR-7 and docs/REFERENCES.md #12 recorded
- 2026-11-03 · +S-drafting-028 · decision: none -- ported from ant-peer-review's output-language check (script and regional terms): a Taiwan statement with mainland terms, or the reverse, tells readers where it was written; checked, not rewritten
- 2026-11-10 · +S-drafting-029 · decision: none -- from the user's own notes on apology statements (2026-11-10): the order of moves, an explicit correction of earlier statements, and the trap phrases
- 2026-11-10 · +S-drafting-030 · decision: none -- from the user's own notes on apology statements: one statement, many readers, and how much of it each gets
- 2026-11-10 · +S-drafting-031 · decision: none -- user: 按你建議 (phase 1 of the legal gap review): citing legal advice in public can waive privilege; advisory like W1-W18
- 2026-12-07 · +S-drafting-032 (user: 評估 ant-peer 出現如下選項時，應該要先把兩個版本的全文都列出，版本間要有明顯區隔，否則使用者不會知道這兩版本長什麼樣，無法選，同時看 ant-pr 是否也有類似問題; 同樣問題在 ant-pr 的 draft.pick) · decision: none -- the pick named only id, approach, verdict and rate
