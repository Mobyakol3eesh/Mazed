"""Spawn separate agy CLI sessions per role with Hydrogen effort tiers and peer rooms."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class RoleSpec:
    agent_name: str
    effort: str
    max_recommended: int
    arg_name: str


ROLE_SPECS: dict[str, RoleSpec] = {
    "team-lead": RoleSpec("team-lead", "xhigh", 1, "team_lead"),
    "senior-engineer": RoleSpec("senior-engineer", "high", 2, "senior"),
    "code-reviewer": RoleSpec("code-reviewer", "medium", 1, "reviewer"),
    "test-engineer": RoleSpec("test-engineer", "medium", 2, "test_engineer"),
    "junior-engineer": RoleSpec("junior-engineer", "low", 4, "junior"),
    "tester": RoleSpec("tester", "low", 2, "tester"),
}


def sanitize_task_id(raw: str) -> str:
    """Normalize a task identifier into a filesystem-safe kebab-case slug."""
    slug = re.sub(r"[^a-z0-9-]+", "-", raw.strip().lower()).strip("-")
    if not slug:
        raise ValueError("task-id must contain at least one alphanumeric character")
    return slug


def build_agent_brief(
    agent_id: str,
    spec: RoleSpec,
    task: str,
    task_id: str,
    peer_room: Path | None,
    pr_dir: Path,
    peer_count: int,
) -> str:
    """Create a self-contained assignment prompt for a spawned role CLI session."""
    lines = [
        f"You are `{agent_id}` (`--agent {spec.agent_name}`, Hydrogen effort `{spec.effort}`).",
        f"Task ID: {task_id}",
        f"Assignment: {task}",
        f"PR Handoff Directory: {pr_dir}",
    ]
    if peer_room is not None and peer_count > 1:
        lines.extend(
            [
                f"Shared Peer Room ({peer_count} peers at your tier): {peer_room}",
                (
                    "Coordinate interfaces and file ownership with your peers using:\n"
                    f'  python .agents/skills/mazed-team-workflow/scripts/peer_chat.py read --room "{peer_room}"\n'
                    f'  python .agents/skills/mazed-team-workflow/scripts/peer_chat.py post --room "{peer_room}" --sender {agent_id} --msg "..."'
                ),
            ]
        )
    if spec.agent_name in {"senior-engineer", "junior-engineer", "test-engineer"}:
        lines.append(
            "Submit your completed changes upward via a Pull Request (gh pr create or a PR markdown file "
            f"in {pr_dir} using .agents/skills/mazed-team-workflow/references/pr-handoff-template.md)."
        )
    elif spec.agent_name == "code-reviewer":
        lines.append(
            "Review PR diffs read-only against architecture rules and known prototype quirks, then post "
            f"APPROVE or REQUEST_CHANGES on the PR or in {pr_dir}."
        )
    elif spec.agent_name == "tester":
        lines.append(
            "Run verification checks (check_repo.py, pytest, headless imports) read-only and post structured "
            f"QA Feedback (PASS/FAIL/BLOCKED + routed action items) on the PR or in {pr_dir}."
        )
    elif spec.agent_name == "team-lead":
        lines.append(
            "Coordinate architecture, monitor peer/PR progress, and gate acceptance on code-reviewer + tester sign-off."
        )
    return "\n".join(lines)


def write_launcher_assets(
    run_dir: Path,
    agent_id: str,
    spec: RoleSpec,
    brief: str,
    child_mode: str,
    agy_cmd: str,
) -> tuple[Path, Path, list[str]]:
    """Persist prompt and PowerShell launch script; return paths and headless argv."""
    prompt_path = run_dir / "prompts" / f"{agent_id}.txt"
    prompt_path.parent.mkdir(parents=True, exist_ok=True)
    prompt_path.write_text(brief, encoding="utf-8")

    ps1_path = run_dir / "launch" / f"{agent_id}.ps1"
    ps1_path.parent.mkdir(parents=True, exist_ok=True)
    escaped_prompt = str(prompt_path).replace("'", "''")
    ps1_lines = [
        f"$Host.UI.RawUI.WindowTitle = '{agent_id} ({spec.effort})'",
        f"$prompt = Get-Content -Raw -Encoding UTF8 '{escaped_prompt}'",
        f"& '{agy_cmd}' --agent '{spec.agent_name}' --effort '{spec.effort}' '--mode={child_mode}' -i $prompt",
    ]
    ps1_path.write_text("\n".join(ps1_lines) + "\n", encoding="utf-8")

    headless_argv = [
        agy_cmd,
        "--agent",
        spec.agent_name,
        "--effort",
        spec.effort,
        f"--mode={child_mode}",
        "-p",
        brief,
        "--output-format",
        "json",
    ]
    return prompt_path, ps1_path, headless_argv


def launch_interactive_session(ps1_path: Path, agent_id: str, repo_root: Path) -> str:
    """Open a separate Windows Terminal tab or PowerShell console window."""
    if os.name != "nt":
        return f"Interactive terminal launch is tailored for Windows; run `pwsh -NoExit -File {ps1_path}` manually."
    wt_exe = shutil.which("wt.exe") or shutil.which("wt")
    if wt_exe:
        subprocess.Popen(
            [
                wt_exe,
                "-w",
                "0",
                "new-tab",
                "--title",
                agent_id,
                "-d",
                str(repo_root),
                "powershell.exe",
                "-NoExit",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(ps1_path),
            ],
            cwd=str(repo_root),
        )
        return f"Opened Windows Terminal tab via {wt_exe}"

    subprocess.Popen(
        [
            "powershell.exe",
            "-NoExit",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(ps1_path),
        ],
        cwd=str(repo_root),
        creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0),
    )
    return "Opened separate PowerShell console window"


def launch_headless_session(
    argv: list[str],
    log_dir: Path,
    agent_id: str,
    repo_root: Path,
) -> subprocess.Popen[bytes]:
    """Start a headless agy -p process writing JSON output to logs/."""
    log_dir.mkdir(parents=True, exist_ok=True)
    with (log_dir / f"{agent_id}.json").open("wb") as stdout_file, (log_dir / f"{agent_id}.err.log").open(
        "wb"
    ) as stderr_file:
        return subprocess.Popen(
            argv,
            cwd=str(repo_root),
            stdout=stdout_file,
            stderr=stderr_file,
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Spawn separate agy CLI sessions per Mazed team role.")
    parser.add_argument("--task", required=True, help="Feature, bug, or refactor task description")
    parser.add_argument("--task-id", required=True, help="Short task slug (creates .agents/runtime/<task-id>/)")
    parser.add_argument("--team-lead", type=int, default=0, help="Number of team-lead CLI sessions (default 0)")
    parser.add_argument("--senior", type=int, default=0, help="Number of senior-engineer CLI sessions (default 0)")
    parser.add_argument("--junior", type=int, default=0, help="Number of junior-engineer CLI sessions (default 0)")
    parser.add_argument("--test-engineer", type=int, default=0, help="Number of test-engineer CLI sessions (default 0)")
    parser.add_argument("--reviewer", type=int, default=0, help="Number of code-reviewer CLI sessions (default 0)")
    parser.add_argument("--tester", type=int, default=0, help="Number of tester CLI sessions (default 0)")
    parser.add_argument(
        "--execution-mode",
        choices=("interactive", "headless"),
        default="interactive",
        help="Spawn interactive CLI windows/tabs (-i) or headless background JSON processes (-p)",
    )
    parser.add_argument(
        "--child-mode",
        choices=("default", "accept-edits", "auto", "plan"),
        default="accept-edits",
        help="agy --mode flag passed to spawned child CLI sessions",
    )
    parser.add_argument("--force", action="store_true", help="Bypass per-role headcount sanity caps")
    parser.add_argument("--dry-run", action="store_true", help="Create run workspace and manifest without spawning agy")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[4],
        help="Repository root directory",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    task_id = sanitize_task_id(args.task_id)
    repo_root = args.root.resolve()

    counts: dict[str, int] = {}
    for role_name, spec in ROLE_SPECS.items():
        count = getattr(args, spec.arg_name)
        if count < 0:
            print(f"Role count for '{role_name}' cannot be negative.", file=sys.stderr)
            return 1
        if not args.force and count > spec.max_recommended:
            print(
                f"Requested {count} '{role_name}' sessions exceeds sanity cap {spec.max_recommended} "
                "(pass --force to override).",
                file=sys.stderr,
            )
            return 1
        counts[role_name] = count

    if sum(counts.values()) == 0:
        print("At least one agent count must be > 0.", file=sys.stderr)
        return 1

    agy_cmd = shutil.which("agy") or "agy"
    if not args.dry_run and shutil.which("agy") is None:
        print("Could not find 'agy' executable on PATH.", file=sys.stderr)
        return 1

    run_dir = repo_root / ".agents" / "runtime" / task_id
    rooms_dir = run_dir / "rooms"
    pr_dir = run_dir / "prs"
    log_dir = run_dir / "logs"
    rooms_dir.mkdir(parents=True, exist_ok=True)
    pr_dir.mkdir(parents=True, exist_ok=True)

    spawned: list[dict[str, object]] = []
    headless_procs: list[tuple[str, subprocess.Popen[bytes]]] = []

    for role_name, spec in ROLE_SPECS.items():
        count = counts[role_name]
        if count == 0:
            continue
        peer_room: Path | None = None
        if count > 1:
            peer_room = rooms_dir / f"{role_name}-chat.md"
            if not peer_room.exists():
                peer_room.write_text(
                    f"# Shared Peer Room: {role_name} ({task_id})\n\n",
                    encoding="utf-8",
                )

        for idx in range(1, count + 1):
            agent_id = f"{role_name}-{idx}" if count > 1 else role_name
            brief = build_agent_brief(agent_id, spec, args.task, task_id, peer_room, pr_dir, count)
            prompt_path, ps1_path, headless_argv = write_launcher_assets(
                run_dir, agent_id, spec, brief, args.child_mode, agy_cmd
            )
            status = "dry-run"
            if not args.dry_run:
                if args.execution_mode == "interactive":
                    status = launch_interactive_session(ps1_path, agent_id, repo_root)
                else:
                    proc = launch_headless_session(headless_argv, log_dir, agent_id, repo_root)
                    headless_procs.append((agent_id, proc))
                    status = f"started-headless (pid={proc.pid})"

            spawned.append(
                {
                    "agentId": agent_id,
                    "role": spec.agent_name,
                    "effort": spec.effort,
                    "childMode": args.child_mode,
                    "executionMode": args.execution_mode,
                    "peerRoom": str(peer_room) if peer_room else None,
                    "promptFile": str(prompt_path),
                    "launchScript": str(ps1_path),
                    "headlessCommandPreview": " ".join(headless_argv[:6] + ["..."]),
                    "status": status,
                }
            )

    manifest = {
        "taskId": task_id,
        "task": args.task,
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "executionMode": args.execution_mode,
        "childMode": args.child_mode,
        "dryRun": args.dry_run,
        "prDirectory": str(pr_dir),
        "agents": spawned,
    }
    manifest_path = run_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"Initialized team run '{task_id}' ({len(spawned)} CLI agent(s)) -> {manifest_path}")
    for entry in spawned:
        print(f"  - {entry['agentId']} [effort={entry['effort']}, mode={entry['childMode']}]: {entry['status']}")

    if headless_procs:
        print("Waiting for headless CLI sessions to finish...")
        failures = 0
        for agent_id, proc in headless_procs:
            code = proc.wait()
            print(f"  - {agent_id} exited with code {code}")
            if code != 0:
                failures += 1
        return 1 if failures else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
