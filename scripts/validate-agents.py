#!/usr/bin/env python3
"""Validate V2 agents; optionally compare with a Git ref or a directory snapshot."""

import argparse
import re
import subprocess
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
FRONTMATTER = re.compile(rb"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", re.S)
LEGACY = {"tools", "permission", "temperature", "top_p", "prompt", "disable", "maxSteps", "options", "variant"}


class UniqueLoader(yaml.SafeLoader):
    pass


def unique_mapping(loader, node):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if key in result:
            raise ValueError(f"Duplicate YAML key: {key}")
        result[key] = loader.construct_object(value_node)
    return result


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def parse(raw):
    match = FRONTMATTER.match(raw)
    if not match:
        raise ValueError("Missing YAML frontmatter")
    data = yaml.load(match.group(1), Loader=UniqueLoader)
    if not isinstance(data, dict):
        raise ValueError("Frontmatter must be a mapping")
    return data, raw[match.end():]


def migrated_permissions(data):
    """Normalize the simple V1 permission/tool maps used by this catalogue."""
    actions = {"bash": "shell", "write": "edit", "patch": "edit", "task": "subagent"}
    effects = {}
    for tool, enabled in data.get("tools", {}).items():
        if type(enabled) is not bool:
            raise ValueError(f"Expected boolean tools.{tool}")
        action = actions.get(tool, tool)
        effect = "allow" if enabled else "deny"
        if action in effects and effects[action] != effect:
            raise ValueError(f"Conflicting legacy tool rules for {action}")
        effects[action] = effect
    for tool, effect in data.get("permission", {}).items():
        if effect not in ("allow", "ask", "deny"):
            raise ValueError(f"Unsupported legacy permission.{tool}")
        effects[actions.get(tool, tool)] = effect
    return [{"action": action, "resource": "*", "effect": effect} for action, effect in effects.items()]


def validate(data):
    if LEGACY & data.keys():
        raise ValueError(f"Legacy agent fields: {sorted(LEGACY & data.keys())}")
    if not isinstance(data.get("description"), str) or not data["description"].strip():
        raise ValueError("description must be a non-empty string")
    if data.get("mode") not in ("primary", "subagent", "all"):
        raise ValueError("Invalid mode")
    if "steps" in data and (type(data["steps"]) is not int or data["steps"] <= 0):
        raise ValueError("steps must be a positive integer")
    rules = data.get("permissions")
    if not isinstance(rules, list):
        raise ValueError("permissions must be a list")
    for rule in rules:
        if not isinstance(rule, dict) or set(rule) != {"action", "resource", "effect"}:
            raise ValueError("Each permission requires action, resource and effect")
        if any(not isinstance(rule[key], str) or not rule[key] for key in rule):
            raise ValueError("Permission values must be non-empty strings")
        if rule["effect"] not in ("allow", "ask", "deny"):
            raise ValueError("Invalid permission effect")
        if rule["action"] in ("bash", "write", "patch", "task"):
            raise ValueError(f"Legacy permission action: {rule['action']}")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    baseline = parser.add_mutually_exclusive_group()
    baseline.add_argument("--baseline-ref", help="Pre-migration Git ref (Git-normalized line endings)")
    baseline.add_argument("--baseline-dir", type=Path, help="Pre-migration directory snapshot (exact bytes)")
    args = parser.parse_args()
    paths = sorted(path for path in (ROOT / "categories").rglob("*.md") if path.name != "README.md")
    if not paths:
        parser.exit(1, "FAIL: No agent files found\n")
    if args.baseline_ref or args.baseline_dir:
        if args.baseline_dir:
            original_paths = {
                path.relative_to(args.baseline_dir).as_posix()
                for path in (args.baseline_dir / "categories").rglob("*.md")
                if path.name != "README.md"
            }
        else:
            original_paths = git("ls-tree", "-r", "--name-only", args.baseline_ref, "--", "categories").decode().splitlines()
            original_paths = {path for path in original_paths if path.endswith(".md") and Path(path).name != "README.md"}
        if original_paths != {path.relative_to(ROOT).as_posix() for path in paths}:
            parser.exit(1, "FAIL: Agent paths differ from the baseline\n")
    failures = []
    for path in paths:
        relative = path.relative_to(ROOT).as_posix()
        try:
            raw = path.read_bytes()
            data, body = parse(raw)
            validate(data)
            if args.baseline_ref or args.baseline_dir:
                before_raw = (args.baseline_dir / relative).read_bytes() if args.baseline_dir else git("show", f"{args.baseline_ref}:{relative}")
                before, before_body = parse(before_raw)
                expected = {key: value for key, value in before.items() if key not in ("tools", "permission", "temperature")}
                expected["permissions"] = migrated_permissions(before)
                if data != expected:
                    raise ValueError("Frontmatter differs from the expected migration")
                comparable_body = body if args.baseline_dir else body.replace(b"\r\n", b"\n")
                comparable_before = before_body if args.baseline_dir else before_body.replace(b"\r\n", b"\n")
                if comparable_body != comparable_before:
                    raise ValueError("Markdown body bytes changed")
                newline = b"\r\n" if b"\r\n" in before_raw else b"\n"
                if args.baseline_dir and newline == b"\r\n" and b"\n" in raw.replace(b"\r\n", b""):
                    raise ValueError("Introduced LF-only lines into a CRLF file")
                if args.baseline_dir and newline == b"\n" and b"\r\n" in raw:
                    raise ValueError("Introduced CRLF into an LF file")
        except (ValueError, yaml.YAMLError, subprocess.CalledProcessError) as error:
            failures.append(f"{relative}: {error}")
    if failures:
        parser.exit(1, "\n".join(failures) + "\n")
    coverage = ""
    if args.baseline_dir:
        coverage = " + baseline permissions, metadata, exact body bytes and line endings"
    elif args.baseline_ref:
        coverage = " + baseline permissions, metadata and Git-normalized body"
    print(f"PASS: {len(paths)} V2 agents (YAML and permission structure{coverage})")


if __name__ == "__main__":
    main()
