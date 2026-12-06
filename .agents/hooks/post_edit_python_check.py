"""PostToolUse lifecycle hook validating Python and JSON edits."""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

PATH_KEYS = ("Path", "TargetFile", "AbsolutePath", "path")


def resolve_target(args: dict[str, object], cwd: str | None) -> Path | None:
    """Resolve the modified file path from tool call arguments."""
    raw_path = None
    for key in PATH_KEYS:
        val = args.get(key)
        if isinstance(val, str) and val.strip():
            raw_path = val.strip()
            break
    if not raw_path:
        return None
    candidate = Path(raw_path)
    if not candidate.is_absolute():
        base = Path(cwd).resolve() if cwd else Path(__file__).resolve().parents[2]
        candidate = (base / candidate).resolve()
    return candidate


def validate_file(target: Path) -> str | None:
    """Return an error summary if target has invalid Python or JSON syntax."""
    if not target.is_file():
        return None
    suffix = target.suffix.lower()
    if suffix == ".py":
        try:
            ast.parse(target.read_text(encoding="utf-8"), filename=str(target))
        except SyntaxError as exc:
            return (
                f"File saved, BUT Python syntax check failed in {target}: "
                f"SyntaxError at line {exc.lineno}, col {exc.offset}: {exc.msg}. Fix before proceeding."
            )
    elif suffix == ".json":
        try:
            json.loads(target.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            return (
                f"File saved, BUT JSON validation failed in {target}: "
                f"{exc}. Fix before proceeding."
            )
    return None


def main() -> int:
    try:
        raw = sys.stdin.read().strip()
        payload = json.loads(raw) if raw else {}
    except Exception:
        print("{}")
        return 0

    if payload.get("error"):
        print("{}")
        return 0

    tool_call = payload.get("toolCall")
    if not isinstance(tool_call, dict):
        print("{}")
        return 0
    args = tool_call.get("args")
    if not isinstance(args, dict):
        print("{}")
        return 0

    target = resolve_target(args, payload.get("cwd") if isinstance(payload.get("cwd"), str) else None)
    if target is None:
        print("{}")
        return 0

    error_msg = validate_file(target)
    if error_msg:
        print(json.dumps({"overwriteResult": error_msg}))
    else:
        print("{}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
