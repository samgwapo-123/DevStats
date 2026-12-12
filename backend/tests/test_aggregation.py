import json
from datetime import datetime, timezone
from pathlib import Path

from app.services.aggregation import aggregate_languages, aggregate_summary

FIXTURES = Path(__file__).parent / "fixtures"


def load_fixture(name: str):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def test_summary_counts_excludes_forks_and_keeps_private_data_for_me() -> None:
    result = aggregate_summary(
        load_fixture("profile.json"),
        load_fixture("repos.json"),
        now=datetime(2026, 12, 12, tzinfo=timezone.utc),
    )

    assert result["repos"] == {"public": 3, "private": 1, "non_fork": 3}
    assert result["totals"] == {"stars": 46, "forks": 12}
    assert result["activity"] == {"active": 2, "recent": 1, "stale": 0}
    assert result["top_repos"][0]["name"] == "secret-project"
    assert result["top_repos"][0]["visibility"] == "private"


def test_public_summary_does_not_include_private_repo_data() -> None:
    result = aggregate_summary(
        load_fixture("profile.json"),
        load_fixture("repos.json"),
        public_only=True,
        now=datetime(2026, 12, 12, tzinfo=timezone.utc),
    )

    serialized = json.dumps(result).lower()
    assert "secret-project" not in serialized
    assert "private" not in serialized
    assert result["repos"] == {"public": 3, "non_fork": 2}
    assert result["totals"] == {"stars": 16, "forks": 4}


def test_language_totals_exclude_private_and_forked_repositories() -> None:
    result = aggregate_languages(
        load_fixture("repos.json"),
        {
            "sample-dev/web-app": {"TypeScript": 900, "CSS": 100},
            "sample-dev/tools": {"Python": 500},
            "sample-dev/secret-project": {"Rust": 7000},
            "sample-dev/upstream-copy": {"Go": 9000},
        },
        public_only=True,
    )

    assert {item["language"]: item["bytes"] for item in result["bytes"]} == {
        "TypeScript": 900,
        "CSS": 100,
        "Python": 500,
    }
    assert result["repository_counts"] == {"Python": 1, "TypeScript": 1}


def test_language_output_groups_languages_after_top_eight() -> None:
    repos = [{"name": f"repo-{i}", "private": False, "fork": False} for i in range(10)]
    languages = {"repo-0": {f"Lang{i}": 100 - i for i in range(10)}}

    result = aggregate_languages(repos, languages)

    assert len(result["bytes"]) == 9
    assert result["bytes"][-1] == {"language": "Other", "bytes": 183}
