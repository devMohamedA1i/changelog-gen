# cli-changelog-gen

Conventional-commit parser generating grouped Markdown release notes and SemVer bump suggestions.

Built in Python for developer CLI workflows and media automation—fast, scriptable, and offline-testable.

## Problem

Release notes assembled by hand are inconsistent and miss breaking changes. This tool parses conventional commits, groups them, detects breaking changes, and suggests the next version.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Generate notes from a log file:

```bash
git log --pretty=format:'%h %s' v1.2.0..HEAD > commits.txt
cli-changelog-gen commits.txt --current-version 1.2.0 --output CHANGELOG.md
```

3. Emit JSON for automation:

```bash
cli-changelog-gen commits.txt --current-version 1.2.0 --json
```

## Architecture

The parser recognises optional short hashes, types, scopes, `!` breaking markers, and `BREAKING CHANGE:` bodies. Groups map to Features, Bug Fixes, Performance, Documentation, Refactoring, Tests, Build and CI, and Chores. Version suggestion is major for breaking, minor for features, patch for fixes/performance.

## Usage

```python
from cli_changelog_gen import next_version, parse_log, render_changelog

commits = parse_log(open("commits.txt").read())
print(render_changelog(commits, version=next_version("1.2.0", commits)))
```

CLI flags: positional `input`, `--current-version`, `--output/-o`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
