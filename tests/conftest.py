import os

import httpx
import pytest

API_BASE = os.environ.get("API_BASE", "http://api:8000")


@pytest.fixture(scope="session")
def api_base() -> str:
    return API_BASE


@pytest.fixture
def client(api_base: str) -> httpx.Client:
    with httpx.Client(base_url=api_base, timeout=10.0) as c:
        yield c
