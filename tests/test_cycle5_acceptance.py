"""Cycle 5 acceptance — AC-5.1 ~ 5.8."""
import pytest


# ---- AC-5.4: feedparser + uv.lock ------------------------------------------


def test_feedparser_in_uv_lock():
    """uv.lock 에 feedparser 가 포함되어 있는지 검증."""
    from pathlib import Path
    repo_root = Path(__file__).parent.parent
    lock = (repo_root / "uv.lock").read_text()
    assert "feedparser" in lock, "feedparser missing in uv.lock — run `uv lock`"


def test_pyproject_has_feedparser():
    from pathlib import Path
    repo_root = Path(__file__).parent.parent
    pyproject = (repo_root / "pyproject.toml").read_text()
    assert "feedparser" in pyproject


def test_settings_has_rss_feeds_field():
    from app.config import Settings
    s = Settings()
    assert hasattr(s, "rss_feeds")
    assert s.rss_feeds == ""  # default empty
