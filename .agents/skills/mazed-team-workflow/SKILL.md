---
name: mazed-team-workflow
description: >-
  Use this skill when dispatching multi-agent engineering work, launching
  separate agy CLI sessions per role, coordinating same-tier peers in shared
  conversations, or handing off work across hierarchy levels via Pull Requests
  and QA feedback.
---

# Mazed Multi-Agent Team Workflow

Follow this two-axis protocol whenever collaborating across Mazed's role-based engineering team (`engineering-manager`, `team-lead`, `senior-engineer`, `code-reviewer`, `test-engineer`, `junior-engineer`, `tester`).

## 1. Intake & Separate CLI Sessions (`engineering-manager`)

1. Analyze the work item (`feature`, `bug`, `refactor`, or `test-coverage`) against `.agents/docs/unity-parity-roadmap.md`.
2. Choose a **reasonable headcount** per role (do not over-spawn):
   - **Small bug / single script**: `0` team-lead, `0` senior, `1` junior, `1` test-engineer, `1` code-reviewer, `1` tester.
   - **Standard feature**: `0–1` team-lead, `1` senior, `1–2` junior, `1` test-engineer, `1` code-reviewer, `1` tester.
   - **Large multi-module Unity subsystem**: `1` team-lead, `1–2` senior, `2–3` junior, `1–2` test-engineer, `1` code-reviewer, `1` tester.
3. Preview the run first or launch separate CLI sessions with [spawn_cli_team.py](./scripts/spawn_cli_team.py):
   ```powershell
   python .agents/skills/mazed-team-workflow/scripts/spawn_cli_team.py `
     --task "Implement Time service" `
     --task-id phase1-time `
     --senior 1 --junior 2 --test-engineer 1 --reviewer 1 --tester 1 `
     --dry-run
   ```
   Remove `--dry-run` (running outside the sandbox if required on Windows) to initialize `.agents/runtime/<task-id>/` and spawn separate `agy` CLI sessions with each role's `--agent`, `--effort`, and `--mode` flags.

## 2. Horizontal Communication: Shared Peer Conversations (Same Tier)

When 2+ agents of the **same role** run concurrently (e.g., `junior-engineer-1`, `junior-engineer-2`, `junior-engineer-3`):

- **Separate CLI sessions**: Coordinate in your role's shared room under `.agents/runtime/<task-id>/rooms/<role>-chat.md` using [peer_chat.py](./scripts/peer_chat.py):
  ```powershell
  python .agents/skills/mazed-team-workflow/scripts/peer_chat.py read --room .agents/runtime/<task-id>/rooms/junior-engineer-chat.md
  python .agents/skills/mazed-team-workflow/scripts/peer_chat.py post --room .agents/runtime/<task-id>/rooms/junior-engineer-chat.md --sender junior-engineer-1 --msg "Claiming MazedGame/Scripts/player_hud.py"
  ```
- **In-session subagents / `/swarm`**: Use `send_message` with peer `conversationId`s (or `@`-mention peers on the `/swarm` message board when `/swarm` was explicitly started).
- Agree on interfaces and file ownership in the shared room **before** opening Pull Requests.

## 3. Vertical Communication: Pull Requests (Across Hierarchy Levels)

All upward/cross-tier handoffs use Pull Requests formatted with [pr-handoff-template.md](./references/pr-handoff-template.md):

1. **Engineers & `test-engineer` -> PR**: Open a GitHub PR (`gh pr create`) when working with a remote, or write `.agents/runtime/<task-id>/prs/<pr-id>.md` locally with branch/diff context.
2. **`code-reviewer` -> PR Review**: Inspect `gh pr diff` / `git diff` read-only and record `APPROVE` or `REQUEST_CHANGES` with exact file/line findings.
3. **`tester` -> PR QA Feedback**: Run `check_repo.py`, `pytest`, and headless checks read-only, then post a structured **PR QA Feedback** block (`VERDICT: PASS | FAIL | BLOCKED`, failing test IDs, root cause, and routed action items for engineers and `test-engineer`).
4. **`team-lead` -> Merge Gate**: Accept/merge only after `code-reviewer` approves and `tester` reports `VERDICT: PASS`.
