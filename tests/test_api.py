import pytest
from fastapi.testclient import TestClient

from app.core.database import get_session
from app.main import app
from tests.factories import add_repository


@pytest.fixture()
def client(db_session):
    app.dependency_overrides[get_session] = lambda: db_session

    yield TestClient(app)
    app.dependency_overrides.clear()


def test_get_metrics_returns_404_for_unknown_repository(client):
    response = client.get("/api/repositories/1/metrics")

    assert response.status_code == 404
    assert response.json() == {"detail": "Repository not found"}


def test_get_metrics_returns_metrics_for_repository(client, db_session):
    add_repository(db_session)

    response = client.get("/api/repositories/1/metrics")

    assert response.status_code == 200
    assert response.json()["sample_size"] == 0
    assert response.json()["median_response_hours"] is None
