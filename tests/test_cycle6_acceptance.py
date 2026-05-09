"""Cycle 6 acceptance — AC-6.1 ~ 6.3.

cycle 6 = government_grant ≥3건 충족 + PROJECT_DONE 도달 cycle.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).parent.parent
SEED_FILE = REPO_ROOT / "seeds" / "hello_curation.json"


# ---- AC-6.1: seed government_grant ≥3 --------------------------------------


def test_seed_government_grant_geq_3():
    data = json.loads(SEED_FILE.read_text())
    govs = [c for c in data if c.get("category") == "government_grant"]
    assert len(govs) >= 3, f"expected government_grant ≥3, got {len(govs)}"
    titles = {c.get("title") for c in govs}
    assert len(titles) == len(govs), "government_grant 카드 title 중복 — distinct 위반"
    cta_urls = {c.get("cta_url") for c in govs}
    assert len(cta_urls) == len(govs), "government_grant 카드 cta_url 중복 — distinct 위반"


# ---- AC-6.2: cta_url chokepoint (cycle 4 normalize) 회귀 -------------------


def test_seed_cta_urls_pass_normalize_chokepoint():
    from app.curation.normalize import normalize_cta_url
    data = json.loads(SEED_FILE.read_text())
    for card in data:
        result = normalize_cta_url(card["cta_url"])
        assert result is not None, f"seed cta_url failed normalize: {card['title']!r} → {card['cta_url']!r}"
        assert result.startswith("https://")


# ---- AC-6.3: cycle 1+2+3+4+5+6 회귀 collect --------------------------------


def test_cycle1_to_6_collect_no_import_error():
    targets = [
        "tests/test_acceptance.py",
        "tests/test_cycle2_acceptance.py",
        "tests/test_cycle3_acceptance.py",
        "tests/test_cycle4_acceptance.py",
        "tests/test_cycle5_acceptance.py",
        "tests/test_cycle6_acceptance.py",
        "tests/test_e2e_scenario.py",
    ]
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q"] + targets,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert "ERROR" not in result.stdout, f"collection errors:\n{result.stdout[-2000:]}"
