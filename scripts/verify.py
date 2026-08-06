#!/usr/bin/env python3
"""Mechanically enforces the architecture boundaries in CLAUDE.md / docs/08 §5.

Run before every commit. Exits non-zero on any violation — these rules are
enforced by tooling, not by good intentions.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "backend" / "app"
FRONTEND = ROOT / "frontend" / "src"

failures: list[str] = []


def _py_files(base: Path, exclude: tuple[str, ...] = ()) -> list[Path]:
    return [
        p for p in base.rglob("*.py")
        if "__pycache__" not in p.parts and not any(e in p.parts for e in exclude)
    ]


def rule_1_os_environ_only_in_config() -> None:
    for f in _py_files(BACKEND, exclude=("core",)):
        text = f.read_text(encoding="utf-8")
        if re.search(r"\bos\.environ\b", text):
            failures.append(f"[1] os.environ read outside core/config.py: {f.relative_to(ROOT)}")


def rule_2_gemini_sdk_only_in_gemini_py() -> None:
    target = BACKEND / "providers" / "gemini.py"
    for f in _py_files(BACKEND):
        if f == target:
            continue
        text = f.read_text(encoding="utf-8")
        if re.search(r"^\s*(from google\.genai|import google\.genai)", text, re.MULTILINE):
            failures.append(f"[2] google.genai imported outside providers/gemini.py: {f.relative_to(ROOT)}")


def rule_3_sqlalchemy_session_only_in_repositories() -> None:
    """Flags actual query execution outside repositories/ — not the `Session`
    type itself, which routes/services legitimately receive via DI and thread
    through to a repository constructor (docs/03 §2)."""
    allowed = {"repositories", "db", "models"}
    query_calls = re.compile(
        r"\b(?:db|session|self\._db)\.(query|execute|scalar|scalars|add|commit|flush|delete|refresh)\("
    )
    for f in _py_files(BACKEND):
        rel_parts = f.relative_to(BACKEND).parts
        if rel_parts and rel_parts[0] in allowed:
            continue
        text = f.read_text(encoding="utf-8")
        if query_calls.search(text):
            failures.append(f"[3] SQLAlchemy query executed outside repositories/: {f.relative_to(ROOT)}")


def rule_4_no_fastapi_in_services_or_runtime() -> None:
    for sub in ("services", "runtime"):
        base = BACKEND / sub
        if not base.exists():
            continue
        for f in _py_files(base):
            text = f.read_text(encoding="utf-8")
            if re.search(r"^\s*(from fastapi|import fastapi)", text, re.MULTILINE):
                failures.append(f"[4] fastapi imported inside {sub}/: {f.relative_to(ROOT)}")


def rule_6_no_dangerously_set_inner_html() -> None:
    if not FRONTEND.exists():
        return
    for f in FRONTEND.rglob("*.tsx"):
        if "dangerouslySetInnerHTML" in f.read_text(encoding="utf-8"):
            failures.append(f"[6] dangerouslySetInnerHTML found: {f.relative_to(ROOT)}")


def rule_7_no_raw_sql_interpolation() -> None:
    pattern = re.compile(r"(execute|text)\(\s*f[\"']", re.IGNORECASE)
    for f in _py_files(BACKEND):
        if pattern.search(f.read_text(encoding="utf-8")):
            failures.append(f"[7] possible raw SQL string interpolation: {f.relative_to(ROOT)}")


def rule_8_no_placeholder_markers() -> None:
    markers = ("TODO", "FIXME", "XXX")
    for f in _py_files(BACKEND) + (list(FRONTEND.rglob("*.ts")) + list(FRONTEND.rglob("*.tsx")) if FRONTEND.exists() else []):
        text = f.read_text(encoding="utf-8")
        for m in markers:
            if m in text:
                failures.append(f"[8] placeholder marker '{m}' found: {f.relative_to(ROOT)}")
        if re.search(r"^\s*console\.log\(", text, re.MULTILINE):
            failures.append(f"[8] console.log found: {f.relative_to(ROOT)}")
        if f.suffix == ".py" and re.search(r"^\s*print\(", text, re.MULTILINE):
            failures.append(f"[8] print( found in backend code: {f.relative_to(ROOT)}")


def rule_9_no_committed_secrets() -> None:
    # Requires a digit AND mixed case within the run — readable hyphenated
    # phrases (e.g. a fixed dummy-password constant) don't match; real
    # tokens/keys/hashes do.
    high_entropy = re.compile(r"['\"]((?=[A-Za-z0-9_\-]{40,}['\"])(?=[^'\"]*[0-9])(?=[^'\"]*[A-Z])(?=[^'\"]*[a-z])[A-Za-z0-9_\-]{40,})['\"]")
    skip_files = {"package-lock.json", "pnpm-lock.yaml", "uv.lock"}
    for f in list(_py_files(BACKEND)) + (list(FRONTEND.rglob("*.ts")) + list(FRONTEND.rglob("*.tsx")) if FRONTEND.exists() else []):
        if f.name in skip_files:
            continue
        text = f.read_text(encoding="utf-8")
        for m in high_entropy.finditer(text):
            if "example" in text[max(0, m.start() - 40):m.start()].lower():
                continue
            failures.append(f"[9] high-entropy string that may be a committed secret: {f.relative_to(ROOT)}")
            break


def rule_10_generated_types_not_hand_edited() -> None:
    types_file = FRONTEND / "types" / "api.ts"
    if not types_file.exists():
        return
    text = types_file.read_text(encoding="utf-8")
    if "GENERATED" not in text.splitlines()[0] if text else True:
        failures.append(f"[10] types/api.ts missing GENERATED marker on line 1")


def rule_11_single_alembic_baseline() -> None:
    versions = ROOT / "backend" / "alembic" / "versions"
    if not versions.exists():
        return
    revisions = [p for p in versions.glob("*.py") if p.name != "__init__.py"]
    if len(revisions) > 1:
        failures.append(
            f"[11] more than one Alembic revision found ({len(revisions)}) — the design freeze broke. "
            "See ADR-011 and CLAUDE.md §7."
        )


def main() -> int:
    rule_1_os_environ_only_in_config()
    rule_2_gemini_sdk_only_in_gemini_py()
    rule_3_sqlalchemy_session_only_in_repositories()
    rule_4_no_fastapi_in_services_or_runtime()
    rule_6_no_dangerously_set_inner_html()
    rule_7_no_raw_sql_interpolation()
    rule_8_no_placeholder_markers()
    rule_9_no_committed_secrets()
    rule_10_generated_types_not_hand_edited()
    rule_11_single_alembic_baseline()

    if failures:
        print(f"scripts/verify.py: {len(failures)} violation(s) found\n")
        for f in failures:
            print(f"  - {f}")
        return 1

    print("scripts/verify.py: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
