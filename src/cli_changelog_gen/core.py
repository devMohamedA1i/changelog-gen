"""Conventional-commit parser and SemVer bump suggestions."""

from __future__ import annotations

import re
from dataclasses import dataclass

_COMMIT = re.compile(
    r"^(?:[0-9a-f]{4,40}\s+)?(?P<type>feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)(?:\((?P<scope>[^)]+)\))?(?P<bang>!)?:\s*(?P<subject>.+)$"
)
_BREAKING = re.compile(r"(?im)^BREAKING CHANGE:\s*(.+)$")


@dataclass(frozen=True, slots=True)
class Commit:
    type: str
    subject: str
    scope: str = ""
    breaking: bool = False
    hash: str = ""
    body: str = ""

    @property
    def label(self):
        return f"{self.scope}: {self.subject}" if self.scope else self.subject


def parse_commit_line(line, body=""):
    match = _COMMIT.match(line.strip())
    if not match:
        return None
    breaking = bool(match.group("bang")) or bool(_BREAKING.search(body or ""))
    return Commit(
        type=match.group("type"),
        subject=match.group("subject").strip(),
        scope=match.group("scope") or "",
        breaking=breaking,
        body=body or "",
    )


def parse_log(text):
    commits = []
    current_subject = None
    current_lines = []
    for line in (text or "").splitlines():
        if parse_commit_line(line) is not None:
            if current_subject is not None:
                parsed = parse_commit_line(current_subject, "\n".join(current_lines))
                if parsed:
                    commits.append(parsed)
            current_subject = line.strip()
            current_lines = []
        elif current_subject is not None:
            current_lines.append(line)
    if current_subject is not None:
        parsed = parse_commit_line(current_subject, "\n".join(current_lines))
        if parsed:
            commits.append(parsed)
    return commits


def group_commits(commits):
    groups = {
        "Features": [],
        "Bug Fixes": [],
        "Performance": [],
        "Documentation": [],
        "Refactoring": [],
        "Tests": [],
        "Build and CI": [],
        "Chores": [],
        "Breaking Changes": [],
    }
    mapping = {
        "feat": "Features",
        "fix": "Bug Fixes",
        "perf": "Performance",
        "docs": "Documentation",
        "refactor": "Refactoring",
        "style": "Refactoring",
        "test": "Tests",
        "build": "Build and CI",
        "ci": "Build and CI",
        "chore": "Chores",
        "revert": "Chores",
    }
    for commit in commits:
        groups[mapping.get(commit.type, "Chores")].append(commit)
        if commit.breaking:
            groups["Breaking Changes"].append(commit)
    return {k: v for k, v in groups.items() if v}


def next_version(current, commits):
    parts = [int(x) for x in current.lstrip("v").split(".")]
    if len(parts) != 3:
        raise ValueError("version must use major.minor.patch")
    major, minor, patch = parts
    if any(c.breaking for c in commits):
        return f"{major + 1}.0.0"
    if any(c.type == "feat" for c in commits):
        return f"{major}.{minor + 1}.0"
    if any(c.type in {"fix", "perf"} for c in commits):
        return f"{major}.{minor}.{patch + 1}"
    return current.lstrip("v")


def render_changelog(commits, version=None, unreleased=True):
    title = f"## [{version}]" if version else "## [Unreleased]"
    lines = [title, ""]
    for group, items in group_commits(commits).items():
        lines.extend([f"### {group}", ""])
        for commit in items:
            prefix = f"{commit.hash} " if commit.hash else ""
            lines.append(f"- {prefix}{commit.label}")
        lines.append("")
    return "\n".join(lines).strip() + "\n"
