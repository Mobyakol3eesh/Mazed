"""File-locked shared peer conversation helper for separate agy CLI sessions."""

from __future__ import annotations

import argparse
import os
import sys
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

if os.name == "nt":
    import msvcrt
else:
    import fcntl


@contextmanager
def locked_file(path: Path, mode: str):
    """Open path with an advisory file lock across separate processes."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open(mode, encoding="utf-8") as handle:
        if os.name == "nt":
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
        else:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        try:
            yield handle
        finally:
            handle.flush()
            if os.name == "nt":
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def ensure_room(room: Path, title: str | None = None) -> None:
    """Create the shared peer room markdown file if it does not already exist."""
    if room.exists():
        return
    header = title or f"Shared Peer Room ({room.stem})"
    with locked_file(room, "a+") as handle:
        handle.seek(0)
        if not handle.read().strip():
            handle.write(f"# {header}\n\n")


def cmd_post(room: Path, sender: str, message: str) -> int:
    """Append a timestamped peer message to the shared room."""
    ensure_room(room)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
    clean_msg = " ".join(message.strip().splitlines())
    entry = f"- **[{timestamp}] `{sender}`**: {clean_msg}\n"
    with locked_file(room, "a+") as handle:
        handle.seek(0, os.SEEK_END)
        handle.write(entry)
    print(f"Posted to {room}: {sender}")
    return 0


def cmd_read(room: Path, tail: int) -> int:
    """Read messages from the shared room (all or last N entries)."""
    if not room.is_file():
        print(f"Room does not exist yet: {room}")
        return 0
    with locked_file(room, "r") as handle:
        lines = handle.readlines()
    if tail > 0 and len(lines) > tail:
        output = lines[:2] + ["...\n"] + lines[-tail:]
    else:
        output = lines
    sys.stdout.write("".join(output))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Shared peer conversation helper for separate agy sessions.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    post_p = subparsers.add_parser("post", help="Append a message to a shared peer room.")
    post_p.add_argument("--room", type=Path, required=True, help="Path to shared room markdown file")
    post_p.add_argument("--sender", required=True, help="Agent instance ID (e.g., junior-engineer-1)")
    post_p.add_argument("--msg", required=True, help="Message body")

    read_p = subparsers.add_parser("read", help="Read messages from a shared peer room.")
    read_p.add_argument("--room", type=Path, required=True, help="Path to shared room markdown file")
    read_p.add_argument("--tail", type=int, default=0, help="Show only last N lines (0 = all)")

    args = parser.parse_args()
    if args.command == "post":
        return cmd_post(args.room, args.sender, args.msg)
    return cmd_read(args.room, args.tail)


if __name__ == "__main__":
    raise SystemExit(main())
