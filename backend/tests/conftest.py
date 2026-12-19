import pytest
from fastapi.testclient import TestClient

from batchflow_sentinel import approvals
from batchflow_sentinel.api import app


@pytest.fixture(autouse=True)
def clear_approval_history():
    approvals._approvals.clear()
    yield
    approvals._approvals.clear()


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
