import json

from cli_changelog_gen import next_version, parse_commit_line, parse_log, render_changelog
from cli_changelog_gen.cli import main

LOG = (
    "abc1234 feat(api): add token endpoint\n"
    "def5678 fix: handle empty body\n"
    "\n"
    "BREAKING CHANGE: response shape changed\n"
    "1234567 docs: update README\n"
)


def test_parse_and_group():
    commits = parse_log(LOG)
    assert [c.type for c in commits] == ["feat", "fix", "docs"]
    assert commits[0].scope == "api"
    text = render_changelog(commits, version="1.0.0")
    assert "### Features" in text
    assert "add token endpoint" in text


def test_breaking_and_versions():
    commits = parse_log(LOG)
    assert next_version("1.2.3", commits) == "2.0.0"
    feat = [parse_commit_line("feat: new")]
    assert next_version("1.2.3", feat) == "1.3.0"
    fix = [parse_commit_line("fix(core): bug")]
    assert next_version("v1.2.3", fix) == "1.2.4"


def test_bang_breaking():
    commit = parse_commit_line("feat(api)!: remove v1")
    assert commit is not None and commit.breaking


def test_cli_json(tmp_path, capsys):
    log = tmp_path / "log.txt"
    log.write_text(LOG)
    assert main([str(log), "--current-version", "1.2.3", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["version"] == "2.0.0"
    assert payload["commits"][0]["scope"] == "api"
