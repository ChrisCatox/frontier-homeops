import pytest
from fastapi.testclient import TestClient

from main import create_app
from providers import SimulatedProvider

ACTOR = {"X-HomeOps-Actor": "pytest"}


@pytest.fixture
def provider():
    return SimulatedProvider()


@pytest.fixture
def client(provider):
    """A fresh app and fresh simulated home per test, so no state leaks between tests."""
    return TestClient(create_app(provider=provider))
