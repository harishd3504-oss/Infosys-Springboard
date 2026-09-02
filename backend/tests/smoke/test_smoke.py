"""
Smoke Test Suite for Sahaayak Platform.
Validates essential system availability, OpenAPI contracts, and baseline security locks.
"""
import pytest
from fastapi.testclient import TestClient
from app.config import settings


@pytest.mark.smoke
def test_smoke_health_check(client: TestClient):
    """
    [SMK-01] Smoke: GET /health returns 200 OK with healthy indicator.
    Arrange: Running FastAPI test client.
    Act: Send GET request to /health.
    Assert: HTTP 200 and status == 'healthy'.
    """
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json().get("status") == "healthy"


@pytest.mark.smoke
def test_smoke_root_endpoint(client: TestClient):
    """
    [SMK-02] Smoke: GET / returns 200 OK with platform metadata.
    Arrange: Running FastAPI test client.
    Act: Send GET request to root /.
    Assert: HTTP 200, status == 'online', and app name matches configuration.
    """
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert body.get("status") == "online"
    assert body.get("app") == settings.PROJECT_NAME
    assert "version" in body


@pytest.mark.smoke
def test_smoke_openapi_docs(client: TestClient):
    """
    [SMK-03] Smoke: GET /docs returns 200 with OpenAPI Swagger UI.
    Arrange: Running FastAPI test client.
    Act: Send GET request to /docs.
    Assert: HTTP 200 with Swagger UI HTML markup.
    """
    response = client.get("/docs")
    assert response.status_code == 200
    assert "swagger" in response.text.lower() or "openapi" in response.text.lower()


@pytest.mark.smoke
def test_smoke_protected_route_blocks_anonymous(client: TestClient):
    """
    [SMK-04] Smoke: Protected endpoints reject unauthenticated access immediately.
    Arrange: Unauthenticated request client.
    Act: Send GET request to /auth/me without headers.
    Assert: HTTP 401 Unauthorized status code.
    """
    response = client.get("/auth/me")
    assert response.status_code == 401
