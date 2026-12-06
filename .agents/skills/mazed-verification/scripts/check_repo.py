"""Repository validator for Mazed's Antigravity (.agents/) AI environment."""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

MAX_RULE_BYTES = 24_000
VALID_RULE_TRIGGERS = {"always_on", "glob", "model_decision", "manual"}
VALID_AGENT_MODELS = {"inherit", "flash_lite", "flash", "pro"}
EFFORT_MARKER_PATTERN = re.compile(r"\[Effort:\s*(low|medium|high|xhigh)\]")
LINK_PATTERN = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)")


def parse_frontmatter(text: str) -> tuple[dict[str, object] | None, str]:
    """Extract simple YAML frontmatter key/value pairs and list items."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return None, text

    data: dict[str, object] = {}
    current_key: str | None = None
    multiline_parts: list[str] = []
    in_folded = False

    def flush_folded() -> None:
        nonlocal current_key, multiline_parts, in_folded
        if in_folded and current_key is not None:
            data[current_key] = " ".join(part.strip() for part in multiline_parts if part.strip())
        multiline_parts = []
        in_folded = False

    for raw in lines[1:end_idx]:
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if raw.startswith((" ", "\t")) and current_key is not None:
            if in_folded:
                multiline_parts.append(stripped)
            elif stripped.startswith("- "):
                existing = data.get(current_key)
                if not isinstance(existing, list):
                    existing = []
                    data[current_key] = existing
                existing.append(stripped[2:].strip().strip("\"'"))
            continue

        flush_folded()
        if ":" not in raw:
            continue
        key, val = raw.split(":", 1)
        key = key.strip()
        val = val.strip()
        current_key = key
        if val in (">-", ">", "|-", "|"):
            in_folded = True
            multiline_parts = []
            data[key] = ""
        elif val == "":
            data[key] = []
        elif val.lower() in ("true", "false"):
            data[key] = val.lower() == "true"
        else:
            data[key] = val.strip("\"'")

    flush_folded()
    body = "\n".join(lines[end_idx + 1 :])
    return data, body


def check_python_ast(path: Path, errors: list[str]) -> None:
    """Validate Python file syntax with ast.parse."""
    try:
        source = path.read_text(encoding="utf-8")
        ast.parse(source, filename=str(path))
    except Exception as exc:
        errors.append(f"Python syntax error in {path}: {exc}")


def check_relative_links(md_path: Path, root: Path, errors: list[str]) -> None:
    """Verify local relative markdown links resolve to existing paths."""
    content = md_path.read_text(encoding="utf-8")
    for match in LINK_PATTERN.finditer(content):
        target = match.group(1).strip()
        if not target or "://" in target or target.startswith(("mailto:", "file:")):
            continue
        resolved = (md_path.parent / target).resolve()
        if not resolved.exists():
            errors.append(f"Broken relative link in {md_path.relative_to(root)}: {target}")


def validate_rules(agents_dir: Path, root: Path, errors: list[str]) -> int:
    """Validate .agents/rules/*.md frontmatter, triggers, and size budget."""
    rules_dir = agents_dir / "rules"
    if not rules_dir.is_dir():
        errors.append("Missing .agents/rules/ directory")
        return 0
    count = 0
    for rule_file in sorted(rules_dir.glob("*.md")):
        count += 1
        size = rule_file.stat().st_size
        if size > MAX_RULE_BYTES:
            errors.append(f"Rule exceeds {MAX_RULE_BYTES} bytes ({size}): {rule_file.relative_to(root)}")
        meta, _ = parse_frontmatter(rule_file.read_text(encoding="utf-8"))
        if not meta or "trigger" not in meta:
            errors.append(f"Rule missing YAML frontmatter 'trigger': {rule_file.relative_to(root)}")
            continue
        trigger = meta["trigger"]
        if trigger not in VALID_RULE_TRIGGERS:
            errors.append(f"Invalid trigger '{trigger}' in {rule_file.relative_to(root)}")
        if trigger == "glob" and not str(meta.get("globs", "")).strip():
            errors.append(f"Glob rule missing 'globs' in {rule_file.relative_to(root)}")
        if trigger == "model_decision" and not str(meta.get("description", "")).strip():
            errors.append(f"model_decision rule missing 'description' in {rule_file.relative_to(root)}")
    return count


def validate_skills(agents_dir: Path, root: Path, errors: list[str]) -> set[str]:
    """Validate .agents/skills/*/SKILL.md frontmatter and relative links."""
    skills_dir = agents_dir / "skills"
    skill_names: set[str] = set()
    if not skills_dir.is_dir():
        errors.append("Missing .agents/skills/ directory")
        return skill_names
    for skill_folder in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
        skill_md = skill_folder / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"Missing SKILL.md in {skill_folder.relative_to(root)}")
            continue
        meta, _ = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        if not meta:
            errors.append(f"Skill missing YAML frontmatter: {skill_md.relative_to(root)}")
            continue
        name = str(meta.get("name", "")).strip()
        desc = str(meta.get("description", "")).strip()
        if name != skill_folder.name:
            errors.append(f"Skill name '{name}' does not match directory '{skill_folder.name}'")
        if not re.fullmatch(r"[a-z0-9-]+", name):
            errors.append(f"Skill name '{name}' must be lowercase hyphenated")
        if not desc:
            errors.append(f"Skill missing 'description': {skill_md.relative_to(root)}")
        skill_names.add(skill_folder.name)
        check_relative_links(skill_md, root, errors)
    return skill_names


def validate_agents(agents_dir: Path, skill_names: set[str], root: Path, errors: list[str]) -> int:
    """Validate .agents/agents/*.md frontmatter, model, tools, effort profile, and linked skills."""
    custom_agents_dir = agents_dir / "agents"
    if not custom_agents_dir.is_dir():
        errors.append("Missing .agents/agents/ directory")
        return 0
    count = 0
    for agent_file in sorted(custom_agents_dir.glob("*.md")):
        count += 1
        meta, body = parse_frontmatter(agent_file.read_text(encoding="utf-8"))
        if not meta:
            errors.append(f"Agent missing YAML frontmatter: {agent_file.relative_to(root)}")
            continue
        name = str(meta.get("name", "")).strip()
        desc = str(meta.get("description", "")).strip()
        model = str(meta.get("model", "")).strip()
        tools = meta.get("tools")
        if name != agent_file.stem:
            errors.append(f"Agent name '{name}' does not match filename '{agent_file.stem}'")
        if not desc:
            errors.append(f"Agent missing 'description': {agent_file.relative_to(root)}")
        elif not EFFORT_MARKER_PATTERN.search(desc):
            errors.append(f"Agent description missing '[Effort: low|medium|high|xhigh]': {agent_file.relative_to(root)}")
        if model not in VALID_AGENT_MODELS:
            errors.append(f"Agent '{name}' has invalid or missing model '{model}'")
        if not isinstance(tools, list) or not tools or not all(isinstance(t, str) and t.strip() for t in tools):
            errors.append(f"Agent '{name}' must declare a non-empty 'tools' list")
        if "## Effort Profile" not in body:
            errors.append(f"Agent '{name}' missing '## Effort Profile' section in body")
        linked_skills = meta.get("skills", [])
        if isinstance(linked_skills, list):
            for s in linked_skills:
                if s not in skill_names:
                    errors.append(f"Agent '{name}' references unknown skill '{s}'")
    return count


def validate_hooks(agents_dir: Path, root: Path, errors: list[str]) -> int:
    """Validate .agents/hooks.json structure and referenced Python hook scripts."""
    hooks_file = agents_dir / "hooks.json"
    if not hooks_file.is_file():
        errors.append("Missing .agents/hooks.json")
        return 0
    try:
        data = json.loads(hooks_file.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"Invalid JSON in .agents/hooks.json: {exc}")
        return 0
    if not isinstance(data, dict):
        errors.append(".agents/hooks.json root must be a JSON object")
        return 0

    flat_events = {"SessionStart", "PreInvocation", "PostInvocation", "Stop"}
    grouped_events = {"PreToolUse", "PostToolUse"}
    hook_count = 0
    for hook_name, spec in data.items():
        if not isinstance(spec, dict):
            errors.append(f"Hook '{hook_name}' must map to an object")
            continue
        for event_name, entries in spec.items():
            if event_name == "enabled":
                continue
            if event_name in flat_events:
                handlers = entries if isinstance(entries, list) else []
                if not isinstance(entries, list):
                    errors.append(f"{hook_name}.{event_name} must be a list")
                for h in handlers:
                    hook_count += _check_handler(h, agents_dir, root, errors)
            elif event_name in grouped_events:
                if not isinstance(entries, list):
                    errors.append(f"{hook_name}.{event_name} must be a list")
                    continue
                for group in entries:
                    if not isinstance(group, dict) or "matcher" not in group or not isinstance(group.get("hooks"), list):
                        errors.append(f"Grouped event {hook_name}.{event_name} requires 'matcher' and 'hooks' list")
                        continue
                    for h in group["hooks"]:
                        hook_count += _check_handler(h, agents_dir, root, errors)
            else:
                errors.append(f"Unsupported hook event '{event_name}' in '{hook_name}'")
    return hook_count


def _check_handler(handler: object, agents_dir: Path, root: Path, errors: list[str]) -> int:
    if not isinstance(handler, dict) or not str(handler.get("command", "")).strip():
        errors.append("Hook handler missing non-empty 'command'")
        return 0
    cmd = str(handler["command"]).strip()
    parts = cmd.split()
    if len(parts) >= 2 and parts[0].startswith("python"):
        script_path = (agents_dir / parts[1]).resolve()
        if not script_path.is_file():
            errors.append(f"Hook script not found: {parts[1]} (resolved {script_path})")
        else:
            check_python_ast(script_path, errors)
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Mazed .agents/ AI environment.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[4], help="Repository root path")
    parser.add_argument("--all-python", action="store_true", help="Also AST-check MazedEngine/, mesh/, and MazedGame/")
    args = parser.parse_args()

    root = args.root.resolve()
    agents_dir = root / ".agents"
    errors: list[str] = []

    for required in ("GEMINI.md", "AGENTS.md", ".agents/docs/unity-parity-roadmap.md"):
        req_path = root / required
        if not req_path.is_file():
            errors.append(f"Missing required file: {required}")
        else:
            check_relative_links(req_path, root, errors)

    rule_count = validate_rules(agents_dir, root, errors)
    skill_names = validate_skills(agents_dir, root, errors)
    agent_count = validate_agents(agents_dir, skill_names, root, errors)
    hook_count = validate_hooks(agents_dir, root, errors)

    for py_file in sorted(agents_dir.rglob("*.py")):
        check_python_ast(py_file, errors)

    if args.all_python:
        for folder in ("MazedEngine", "mesh", "MazedGame"):
            folder_path = root / folder
            if folder_path.is_dir():
                for py_file in sorted(folder_path.rglob("*.py")):
                    check_python_ast(py_file, errors)

    if errors:
        print("Mazed AI environment validation FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"Mazed AI environment validation PASSED "
        f"(rules={rule_count}, skills={len(skill_names)}, agents={agent_count}, hook_handlers={hook_count})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
