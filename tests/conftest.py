from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from simlab.api.app import app
from simlab.engine.store import store


@pytest.fixture(autouse=True)
def reset_store() -> None:
    store.reset_runtime_state()


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)
