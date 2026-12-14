#!/usr/bin/env python3
"""Audit the WarrantyMate distribution before publishing it.

Usage:
    python scripts/audit_repo.py
    python scripts/audit_repo.py --root /path/to/warrantymate

Requires Python 3.10+ and Node.js for fixture validation. PDF text inspection
uses PyMuPDF (``pip install pymupdf``) or the ``pdftotext`` command. The audit
fails if the public report exists but neither PDF reader is available, rather
than presenting an uninspected PDF as checked. No dependencies are installed.

This is a local, read-only distribution audit. It does not contact external
URLs, change files, upload a repository, or establish that all secrets have
been detected. Credential checks are conservative pattern checks. Generated
development folders and Git internals are excluded; original attachments and
private submission folders are forbidden in the distribution being audited.

Every check prints PASS or FAIL. Any failed check gives a nonzero exit status.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET


REQUIRED_FILES = (
    "index.html", "styles.css", "src/app.js", "src/core.js",
    "src/server.mjs", "package.json", "tests/core.test.mjs",
    "README.md", "README.zh-CN.md", "LICENSE", "CONTRIBUTING.md",
    "CITATION.cff", ".gitignore",
    ".github/workflows/ci.yml", ".github/workflows/pages.yml",
    ".github/ISSUE_TEMPLATE/bug_report.md",
    "docs/requirements.md", "docs/data-model.md", "docs/design-system.md",
    "docs/PRIVACY.md", "docs/AI-ASSISTANCE.md", "docs/REFERENCES.md",
    "docs/TESTING.md", "docs/usability-study.md",
    "docs/github-upload.zh-CN.md", "docs/validation-results.md",
    "docs/report/design-report.md", "docs/report/design-report.pdf",
    "data/example-backup.json", "data/invalid-backup.json",
    "data/usability-results-template.csv",
    "scripts/generate_diagrams.py", "scripts/generate_design_snapshots.py",
    "scripts/verify_ui.py", "scripts/audit_repo.py",
)
SNAPSHOT_NAMES = (
    "01-dashboard", "02-add", "03-products", "04-details", "05-backup",
    "06-mobile", "07-validation", "08-empty-state", "09-explore",
    "10-alternative-table", "11-alternative-wizard",
)
DIAGRAM_NAMES = ("01-structure", "02-behavior")
IGNORED_DIRECTORIES = {
    ".git", "node_modules", "__pycache__", ".pytest_cache", ".venv", "venv",
    "_site", "coverage", "playwright-report", "test-results",
}
FORBIDDEN_DIRECTORIES = {
    "upload", "uploads", "work", "private", "submission", "personal-backups",
}
ORIGINAL_ATTACHMENT_NAMES = {
    "03-CST_P2_-.docx", "01-_2026-12-14-16_50_17.md",
    "02-9d5dce2ab8fa155ee9118c160e594832.jpg",
    "CST_P2_赵文帝.docx", "完善项目一文档_2026-12-14 16_50_17.md",
    "9d5dce2ab8fa155ee9118c160e594832.jpg",
}
TEXT_EXTENSIONS = {
    ".md", ".html", ".htm", ".js", ".mjs", ".cjs", ".css", ".json",
    ".txt", ".yml", ".yaml", ".cff", ".svg", ".dot", ".mmd", ".py",
    ".csv", ".xml", ".sh", ".toml", ".ini", ".cfg",
}
SENSITIVE_PATTERNS = (
    ("possible student identifier", re.compile(r"\b20\d{8}\b")),
    ("private key material", re.compile(
        r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----")),
    ("GitHub access token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("GitHub fine-grained token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{30,}\b")),
    ("AWS access key identifier", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("API secret token", re.compile(r"\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{20,}\b")),
)


class Audit:
    def __init__(self, root: Path):
        self.root = root.resolve()
        self.results: list[tuple[str, bool]] = []

    def report(self, name: str, details: list[str], summary: str) -> None:
        passed = not details
        self.results.append((name, passed))
        print(f"{'PASS' if passed else 'FAIL'} | {name} | {summary}")
        for detail in details:
            print(f"  - {detail}")

    def relative(self, path: Path) -> str:
        try:
            return path.relative_to(self.root).as_posix()
        except ValueError:
            return "<outside repository>"


def walk_distribution(root: Path) -> tuple[list[Path], list[Path]]:
    files: list[Path] = []
    directories: list[Path] = []
    for current, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORED_DIRECTORIES)
        directory = Path(current)
        directories.extend(directory / d for d in dirnames)
        files.extend(directory / name for name in sorted(filenames))
    return files, directories


def required_files(audit: Audit) -> None:
    required = list(REQUIRED_FILES)
    required.extend(f"assets/screenshots/{name}.png" for name in SNAPSHOT_NAMES)
    required.extend(f"assets/design/{name}.svg" for name in SNAPSHOT_NAMES)
    required.extend(
        f"assets/diagrams/{name}.{extension}"
        for name in DIAGRAM_NAMES for extension in ("png", "svg", "dot", "mmd")
    )
    errors = []
    for name in required:
        path = audit.root / name
        if not path.is_file():
            errors.append(f"Missing required file: {name}")
        elif path.stat().st_size == 0:
            errors.append(f"Empty required file: {name}")
    audit.report("required deliverables", errors, f"{len(required)} expected files")


def remove_fenced_code(text: str) -> str:
    """Preserve line numbers while removing Markdown fenced code content."""
    output: list[str] = []
    fence_character = ""
    fence_length = 0
    for line in text.splitlines(keepends=True):
        if not fence_character:
            opening = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line.rstrip("\r\n"))
            if opening:
                fence_character = opening.group(1)[0]
                fence_length = len(opening.group(1))
                output.append("\n" if line.endswith("\n") else "")
            else:
                output.append(line)
        else:
            closing_pattern = (
                r"^ {0,3}" + re.escape(fence_character)
                + "{" + str(fence_length) + r",}\s*$"
            )
            if re.match(closing_pattern, line.rstrip("\r\n")):
                fence_character = ""
                fence_length = 0
            output.append("\n" if line.endswith("\n") else "")
    return "".join(output)


def destination(raw: str) -> str:
    """Read a Markdown destination, excluding an optional link title."""
    raw = raw.strip()
    if raw.startswith("<"):
        end = raw.find(">")
        return raw[1:end] if end >= 0 else raw[1:]
    # Spaces in a destination must be escaped or percent encoded. Optional
    # titles follow whitespace; escaped whitespace remains part of the path.
    match = re.match(r"(?:\\.|[^\s])+", raw)
    return match.group(0) if match else ""


def markdown_targets(text: str) -> tuple[list[tuple[str, int]], list[str]]:
    text = remove_fenced_code(text)
    targets: list[tuple[str, int]] = []
    errors: list[str] = []
    # Match ordinary links and images, including one level of parentheses in
    # destinations. Titles and angle-wrapped destinations are handled below.
    inline = re.compile(
        r"!?\[(?:\\.|[^\]\\])*\]\("
        r"((?:\\.|[^()\\]|\((?:\\.|[^()\\])*\))*)\)"
    )
    for match in inline.finditer(text):
        targets.append((destination(match.group(1)), text.count("\n", 0, match.start()) + 1))
    definitions: dict[str, str] = {}
    for match in re.finditer(r"^ {0,3}\[([^\]\n]+)\]:\s*(.+)$", text, re.MULTILINE):
        key = " ".join(match.group(1).split()).casefold()
        if key.startswith("^"):
            continue
        target = destination(match.group(2))
        definitions[key] = target
        targets.append((target, text.count("\n", 0, match.start()) + 1))
    # Explicit and collapsed reference links are checked. Unpaired [1] tokens
    # used as bibliographic citations are not assumed to be Markdown links.
    reference = re.compile(r"!?\[([^\]\n]+)\]\[([^\]\n]*)\]")
    for match in reference.finditer(text):
        key = " ".join((match.group(2) or match.group(1)).split()).casefold()
        if key not in definitions:
            line = text.count("\n", 0, match.start()) + 1
            errors.append(f"line {line}: undefined reference-link label {key!r}")
    for match in re.finditer(
        r"<(?:img|a|source)\b[^>]*?\b(?:src|href)\s*=\s*([\"'])(.*?)\1",
        text, re.IGNORECASE | re.DOTALL,
    ):
        targets.append((match.group(2), text.count("\n", 0, match.start()) + 1))
    return targets, errors


def relative_links(audit: Audit, files: list[Path]) -> None:
    documents = [
        path for path in files
        if path.suffix.lower() == ".md"
        and (path.parent == audit.root or "docs" in path.relative_to(audit.root).parts)
    ]
    errors = []
    checked = 0
    for path in documents:
        targets, parse_errors = markdown_targets(path.read_text(encoding="utf-8"))
        errors.extend(f"{audit.relative(path)}:{error}" for error in parse_errors)
        seen: set[tuple[str, int]] = set()
        for target, line in targets:
            if (target, line) in seen:
                continue
            seen.add((target, line))
            target = re.sub(r"\\([\\ ()\[\]])", r"\1", target)
            if not target or target.startswith("#"):
                continue
            parsed = urlsplit(target)
            if parsed.scheme.lower() in {"file", "sandbox"}:
                errors.append(f"{audit.relative(path)}:{line}: nonportable local-file URI")
                continue
            if parsed.scheme or target.startswith("//"):
                continue
            local_path = unquote(parsed.path)
            if not local_path:
                continue
            checked += 1
            if local_path.startswith(("/", "\\")):
                errors.append(f"{audit.relative(path)}:{line}: absolute local link {local_path!r}")
                continue
            resolved = (path.parent / local_path).resolve()
            if not resolved.is_relative_to(audit.root):
                errors.append(f"{audit.relative(path)}:{line}: link escapes repository")
            elif not resolved.exists():
                errors.append(f"{audit.relative(path)}:{line}: missing target {target!r}")
    audit.report("relative Markdown/image links", errors,
                 f"{checked} local destinations in {len(documents)} documents; external URLs not requested")


def public_contents(audit: Audit, files: list[Path], directories: list[Path]) -> None:
    errors = []
    for path in directories:
        if path.name in FORBIDDEN_DIRECTORIES:
            errors.append(f"Forbidden distribution directory: {audit.relative(path)}")
    for path in files:
        name = path.name
        if name in ORIGINAL_ATTACHMENT_NAMES:
            errors.append(f"Original source attachment present: {audit.relative(path)}")
        elif re.match(r"^CST_P[123]_.*\.(?:docx|pdf)$", name, re.IGNORECASE):
            errors.append(f"Private coursework filename present: {audit.relative(path)}")
        elif (name == ".env" or name.startswith(".env.")) and name != ".env.example":
            errors.append(f"Environment secret file present: {audit.relative(path)}")
        elif path.suffix.lower() in {".pem", ".key", ".p12", ".pfx"}:
            errors.append(f"Credential/key file present: {audit.relative(path)}")
        if path.is_symlink() and not path.resolve().is_relative_to(audit.root):
            errors.append(f"Symlink escapes repository: {audit.relative(path)}")
    audit.report("public distribution contents", errors,
                 f"{len(files)} files inspected for private attachments and credential filenames")


def sensitive_findings(text: str, label: str) -> list[str]:
    findings = []
    for name, pattern in SENSITIVE_PATTERNS:
        for match in pattern.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            # Do not print the matched credential or identifier itself.
            findings.append(f"{label}:{line}: {name}")
    return findings


def source_privacy(audit: Audit, files: list[Path]) -> None:
    errors = []
    checked = 0
    for path in files:
        if path.suffix.lower() not in TEXT_EXTENSIONS and path.name not in {"LICENSE", ".gitignore"}:
            continue
        if path.is_symlink() and not path.resolve().is_relative_to(audit.root):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError) as exc:
            errors.append(f"Cannot inspect {audit.relative(path)}: {type(exc).__name__}")
            continue
        checked += 1
        errors.extend(sensitive_findings(text, audit.relative(path)))
    audit.report("source credential/identifier pattern scan", errors,
                 f"{checked} text files; heuristic scan, not a security certification")


def pdf_privacy(audit: Audit) -> None:
    path = audit.root / "docs/report/design-report.pdf"
    if not path.is_file():
        audit.report("public PDF identifier scan", ["Public PDF has not been generated."], "not inspected")
        return
    errors = []
    text = ""
    reader = ""
    try:
        if importlib.util.find_spec("fitz"):
            import fitz  # Optional local reader; never installed by this script.
            with fitz.open(path) as document:
                if document.page_count == 0:
                    raise ValueError("PDF contains no pages")
                text = "\n".join(page.get_text() for page in document)
            reader = "PyMuPDF"
        elif shutil.which("pdftotext"):
            result = subprocess.run(
                ["pdftotext", str(path), "-"], capture_output=True,
                text=True, encoding="utf-8", errors="replace", timeout=30,
                check=False,
            )
            if result.returncode:
                raise ValueError("pdftotext could not read the public PDF")
            text = result.stdout
            reader = "pdftotext"
        else:
            raise RuntimeError("Install PyMuPDF or provide pdftotext to inspect the public PDF.")
        if not text.strip():
            raise ValueError("No extractable text; inspect the PDF manually before publishing")
        errors.extend(sensitive_findings(text, audit.relative(path)))
    except Exception as exc:
        # Exceptions contain tool/read status, never the entire PDF text.
        errors.append(f"PDF inspection incomplete: {exc}")
    audit.report("public PDF identifier scan", errors,
                 f"{reader or 'no reader'}; checks extractable text, not text embedded in raster images")


def asset_integrity(audit: Audit) -> None:
    errors = []
    checked = 0
    for folder in ("assets/screenshots", "assets/design", "assets/diagrams"):
        directory = audit.root / folder
        if not directory.is_dir():
            errors.append(f"Missing asset directory: {folder}")
            continue
        for path in sorted(directory.iterdir()):
            if path.suffix.lower() == ".png":
                checked += 1
                data = path.read_bytes()
                if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
                    errors.append(f"Invalid PNG header: {audit.relative(path)}")
                elif int.from_bytes(data[16:20], "big") == 0 or int.from_bytes(data[20:24], "big") == 0:
                    errors.append(f"Zero-sized PNG: {audit.relative(path)}")
            elif path.suffix.lower() == ".svg":
                checked += 1
                try:
                    tree = ET.parse(path)
                    if tree.getroot().tag.split("}")[-1] != "svg":
                        raise ValueError("Root element is not SVG")
                except (ET.ParseError, ValueError) as exc:
                    errors.append(f"Invalid SVG {audit.relative(path)}: {exc}")
    audit.report("figure file integrity", errors, f"{checked} PNG/SVG files inspected")


def fixture_validation(audit: Audit) -> None:
    errors = []
    node = shutil.which("node")
    if not node:
        errors.append("Node.js is required to run the actual application backup validator.")
    elif not (audit.root / "src/core.js").is_file():
        errors.append("src/core.js has not been generated.")
    else:
        code = r"""
import { readFileSync } from 'node:fs';
import { validateBackup } from './src/core.js';
const good = validateBackup(readFileSync('data/example-backup.json', 'utf8'), { today: '2026-12-14' });
const bad = validateBackup(readFileSync('data/invalid-backup.json', 'utf8'), { today: '2026-12-14' });
if (!good.ok || good.products.length !== 6 || bad.ok) process.exit(1);
console.log(JSON.stringify({ validRecords: good.products.length, invalidRejected: !bad.ok }));
"""
        try:
            result = subprocess.run(
                [node, "--input-type=module", "--eval", code], cwd=audit.root,
                capture_output=True, text=True, timeout=30, check=False,
            )
            if result.returncode:
                errors.append("Actual core validator did not accept the six-record example and reject the invalid fixture.")
            else:
                outcome = json.loads(result.stdout)
                if outcome != {"validRecords": 6, "invalidRejected": True}:
                    errors.append("Unexpected fixture validation result.")
        except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
            errors.append(f"Fixture validation could not complete: {type(exc).__name__}")
    template = audit.root / "data/usability-results-template.csv"
    try:
        with template.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        if len(rows) != 7 or {row.get("task_id") for row in rows} != {f"T{i}" for i in range(1, 8)}:
            errors.append("Study template must contain exactly the seven planned task rows.")
        if any(value.strip() for row in rows for key, value in row.items() if key != "task_id"):
            errors.append("Blank study template contains participant results.")
    except (OSError, csv.Error, AttributeError) as exc:
        errors.append(f"Cannot inspect study template: {type(exc).__name__}")
    audit.report("example and study fixtures", errors,
                 "fixed baseline 2026-12-14; six valid records, invalid import rejected, study outcomes blank")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    audit = Audit(args.root)
    if not audit.root.is_dir():
        print("FAIL | repository root | directory does not exist")
        return 1
    files, directories = walk_distribution(audit.root)
    checks = (
        ("required deliverables", lambda: required_files(audit)),
        ("relative Markdown/image links", lambda: relative_links(audit, files)),
        ("public distribution contents", lambda: public_contents(audit, files, directories)),
        ("source credential/identifier pattern scan", lambda: source_privacy(audit, files)),
        ("public PDF identifier scan", lambda: pdf_privacy(audit)),
        ("figure file integrity", lambda: asset_integrity(audit)),
        ("example and study fixtures", lambda: fixture_validation(audit)),
    )
    for name, check in checks:
        try:
            check()
        except Exception as exc:
            audit.report(name, [f"Check could not complete: {type(exc).__name__}: {exc}"], "incomplete")
    failures = sum(not passed for _, passed in audit.results)
    print(f"\n{'PASS' if failures == 0 else 'FAIL'} | audit summary | "
          f"{len(audit.results) - failures}/{len(audit.results)} checks passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
