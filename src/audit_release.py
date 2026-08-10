"""Audit the public repository for privacy, licensing, and execution-state violations."""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_SUFFIXES = {".parquet", ".feather", ".sqlite", ".db", ".pkl", ".joblib"}
TEXT_SUFFIXES = {".md", ".py", ".json", ".csv", ".txt", ".yml", ".yaml"}
FORBIDDEN_PATTERNS = {
    "personal_absolute_path": re.compile("/" + "Users" + "/"),
    "private_key": re.compile(r"BEGIN [A-Z ]*PRIVATE KEY"),
    "github_token": re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    "openai_token": re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    "cjk_text": re.compile(r"[\u3400-\u9fff]"),
}


def audit(root: Path = ROOT) -> list[str]:
    violations: list[str] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or ".git" in path.parts:
            continue
        relative = path.relative_to(root)
        if path.suffix.lower() in FORBIDDEN_SUFFIXES:
            violations.append(f"forbidden file type: {relative}")
        if path.stat().st_size > 5_000_000:
            violations.append(f"file exceeds 5 MB: {relative}")
        if path.suffix.lower() in TEXT_SUFFIXES:
            content = path.read_text(encoding="utf-8", errors="ignore")
            for name, pattern in FORBIDDEN_PATTERNS.items():
                if pattern.search(content):
                    violations.append(f"{name}: {relative}")
        if path.suffix.lower() == ".ipynb":
            notebook = json.loads(path.read_text(encoding="utf-8"))
            for cell in notebook.get("cells", []):
                source = "".join(cell.get("source", []))
                for name, pattern in FORBIDDEN_PATTERNS.items():
                    if pattern.search(source):
                        violations.append(f"{name} in notebook source: {relative}")
                for output in cell.get("outputs", []):
                    if output.get("output_type") == "error":
                        violations.append(f"error output in notebook: {relative}")
    return sorted(set(violations))


def main() -> None:
    violations = audit()
    print(f"public_release_audit={'PASS' if not violations else 'FAIL'} violations={len(violations)}")
    for violation in violations:
        print(violation)
    if violations:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
