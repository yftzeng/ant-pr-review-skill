# Feature: menus

On a real terminal every radio and checkbox is driven with the arrow keys:
↑/↓ move, Enter chooses (radio) or confirms (checkbox), Space toggles, number
keys still work, `c` adds a custom value where custom values are allowed, Esc
cancels like Ctrl-C. The menu redraws in place and collapses to one summary
line when answered. Anywhere else (piped input, `--yes`, Claude driving it,
TERM=dumb, ANT_PR_REVIEW_PLAIN=1) the numbered prompts stay as they are.

```gherkin
Feature: menus
  @S-menus-001
  Scenario: arrow down then Enter chooses the second radio option
    Given a radio with options "audit" and "drafting" and default "audit"
    When  the keys Down, Enter are pressed
    Then  the answer is "drafting"

  @S-menus-002
  Scenario: Space and number keys toggle a checkbox, Enter confirms
    Given a checkbox with options opus, sonnet, fable and opus ticked
    When  the keys Down, Space, "3", Enter are pressed
    Then  the answer is ["opus", "sonnet", "fable"]

  @S-menus-003
  Scenario: c adds a custom value and ticks it
    Given a channels checkbox that allows custom values
    When  "c" is pressed, "regulators" is typed and Enter is pressed twice
    Then  the answer is ["custom:regulators"]

  @S-menus-004
  Scenario: confirming with too few ticks shows the reason and stays in the menu
    Given a checkbox that needs at least 2 ticks with only opus ticked
    When  Enter is pressed, then Down, Space, Enter
    Then  the reason is shown once and the answer is ["opus", "sonnet"]

  @S-menus-005
  Scenario: the menu collapses to one summary line when answered
    Given a radio titled "Purpose:"
    When  an option is chosen
    Then  the drawn menu is erased and "? Purpose: Audit" is printed in its place

  @S-menus-006
  Scenario: Esc cancels like Ctrl-C
    When  Esc is pressed in a menu
    Then  KeyboardInterrupt is raised

  @S-menus-007
  Scenario: wide labels are cut to the terminal width by display width
    Given a terminal 20 columns wide and a label of 30 CJK characters
    When  the menu is drawn
    Then  every drawn line is at most 20 columns wide

  @S-menus-008
  Scenario: a real pseudo-terminal drives the CLI with arrow keys
    Given the CLI running in a pty with a saved config
    When  Enter is sent at the purpose question and Down, Enter at the direction question
    Then  the run's intake purpose is "audit" and its direction is "operation"
  @S-menus-009
  Scenario: pasted text with broken UTF-8 is cleaned when it is read, never left to crash a later write
    Given the terminal hands input() a line whose bytes it could not decode (lone surrogates, as Python's surrogateescape gives them)
    When  the line is read
    Then  bytes that form a valid character are put back together ("\udce4\udcb8\udcad" becomes "中") and bytes that do not become "\ufffd"; the run's intake is written
  @S-menus-010
  Scenario: lines pasted at a prompt each keep their own prompt mark, and stay one entry per line
    Given a real terminal (POSIX) at a "›" prompt read line by line until "/done"
    When  the user pastes "第一行", "第二行", "第三行" in one go, plain or wrapped in bracketed-paste markers, then types "/done"
    Then  each line is echoed right after its own "› ", no "› › ›" piles up at the end, and the answers are the three lines, one each
  @S-menus-011
  Scenario: a terminal left in bracketed-paste mode sends no markers into the answers
    Given a real terminal (POSIX) that an earlier program left in bracketed-paste mode, at a "›" prompt read line by line until "/done"
    When  the user pastes "第一行", "第二行", "第三行" and types "/done"
    Then  the program turns the mode off before it reads, the answers are the three lines, one each, and "/done" ends the list
    And   a marker that still arrives ("\x1b[200~", "\x1b[201~") is dropped from the line it came with
  @S-menus-012
  Scenario: the colored prompt mark shows no raw color codes, whichever line editor Python was built with
    Given a real terminal (POSIX) and a Python whose input() goes through GNU readline or libedit
    When  a "›" prompt in color is read
    Then  the terminal shows "›" with no literal "[36m" or "[0m" around it, and the color codes reach input() marked as non-printing
```

## Must NOT
- @N-menus-001 piped or non-terminal input switches the terminal into raw/cbreak mode or expects arrow keys

## Revisions
- 2026-10-22 · +S-menus-001..008 +N-menus-001 · decision: none -- user chose stdlib arrow menus (option B) over adding questionary/prompt_toolkit: keeps zero runtime deps and the in-list custom entry
- 2026-10-22 · forked from ant-peer-review @3ddd7f5; kept unchanged · decision: D-PR-1
- 2026-10-22 · ~S-menus-008 the purpose question now comes first (drafting mode); the pty test takes audit and moves down the direction question · decision: D-0005
- 2026-10-30 · S-menus-001 unchanged: the purpose menu now lists crisis, audit, drafting with audit the default, so Enter still keeps audit; the radio scenario stays generic (user: 就用 crisis，然後放在第一個) · decision: D-0007
- 2026-11-06 · +S-menus-009 input is cleaned of lone surrogates when read (user: 評估 ant peer review 又出錯了 … UnicodeEncodeError: surrogates not allowed) · decision: none -- a bug fix at the input boundary
- 2026-12-07 · +S-menus-010..011 ported from ant-peer-review S-menus-012..013 (user: 評估此問題是否也出現在 ~/ant-pr-review-skill; reproduced here: "› › › /done" after a 3-line paste) · decision: none -- the same input boundary fix
- 2026-12-07 · +S-menus-012 ported from ant-peer-review S-menus-014: libedit in uv's Linux Python 3.13.15 showed "[36m› [0m" once readline was imported (S-menus-010) · decision: none -- color codes in the prompt are marked non-printing when a line editor reads it
