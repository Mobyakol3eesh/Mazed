# Pull Request & QA Feedback Template

## Pull Request Summary
- **PR ID / Branch**: `<branch-or-pr-id>`
- **Author Role**: `<senior-engineer | junior-engineer | test-engineer>`
- **Task / Roadmap Phase**: `<task-id / Phase X>`
- **Goal**: `<1-2 sentence summary>`
- **Files Changed**:
  - `<path/to/file.py>` — `<what changed>`
- **Automated Tests Added / Updated**:
  - `<tests/test_*.py>` (or `N/A`)
- **Peer Coordination Notes**: `<any interface contract agreed in rooms/<role>-chat.md>`
- **Local Pre-Check Commands**:
  - `<command>` -> `<exit code / summary>`

---

## Code Review (`code-reviewer`)
- **Status**: `APPROVE` | `REQUEST_CHANGES`
- **Architecture & Known-Quirk Checks**:
  - Engine (`MazedEngine/`) vs Game (`MazedGame/`) boundary respected: `YES` | `NO`
  - Prototype traps avoided (`.agents/rules/40-known-bugs-and-quirks.md`): `YES` | `NO`
- **Findings**:
  1. `[severity] <file:line>` — `<issue and concrete fix>`

---

## QA Feedback (`tester`)
- **Verdict**: `PASS` | `FAIL` | `BLOCKED`
- **Executed Commands**:
  - `python .agents/skills/mazed-verification/scripts/check_repo.py --all-python` -> `<exit code>`
  - `$env:PYTHONPATH="."; python -m pytest` -> `<exit code, passed/failed counts>`
- **Failures / Gaps Observed**:
  - `<test_id / traceback summary or "None">`
- **Routed Action Items**:
  - **For `junior-engineer` / `senior-engineer`**: `<code defect to fix or "None">`
  - **For `test-engineer`**: `<test bug or missing edge-case coverage or "None">`
  - **For `team-lead`**: `<merge readiness note>`
