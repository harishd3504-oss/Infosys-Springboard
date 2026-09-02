"""
Security Test Suite for Authentication, Role-Based Access Control, and Token Tampering.
"""
import pytest
from fastapi.testclient import TestClient


@pytest.mark.security
@pytest.mark.parametrize("endpoint, method, payload", [
    ("/auth/me", "GET", None),
    ("/admin/stats", "GET", None),
    ("/admin/users", "GET", None),
    ("/voice", "POST", {"target_text": "Sample"}),
    ("/recommendations", "GET", None)
])
def test_security_unauthorized_endpoints(client: TestClient, endpoint: str, method: str, payload: dict):
    """
    [SEC-01] Security: Protected endpoints reject unauthenticated anonymous requests with HTTP 401.
    Arrange: Unauthenticated test client.
    Act: Send HTTP request without Authorization header.
    Assert: HTTP 401 Unauthorized status returned for all sensitive routes.
    """
    if method == "GET":
        resp = client.get(endpoint)
    else:
        resp = client.post(endpoint, json=payload)
    assert resp.status_code == 401


@pytest.mark.security
def test_security_rbac_admin_privilege_escalation(
    client: TestClient, 
    auth_headers: dict, 
    admin_auth_headers: dict
):
    """
    [SEC-02] Security: Role-Based Access Control blocks learner privilege escalation.
    Arrange: Authenticated learner credentials vs authenticated admin credentials.
    Act: Attempt to query /admin/stats with both roles.
    Assert: Learner request receives HTTP 403 Forbidden; Admin request receives HTTP 200 OK.
    """
    # Learner access attempt -> 403 Forbidden
    learner_resp = client.get("/admin/stats", headers=auth_headers)
    assert learner_resp.status_code == 403
    assert "administrator access required" in learner_resp.json().get("detail", "").lower()

    # Admin access attempt -> 200 OK
    admin_resp = client.get("/admin/stats", headers=admin_auth_headers)
    assert admin_resp.status_code == 200
    assert "total_users" in admin_resp.json()


@pytest.mark.security
def test_security_tampered_jwt_token(client: TestClient):
    """
    [SEC-03] Security: Tampered JWT payload signature or invalid cryptographic key rejected.
    Arrange: Forged bearer token.
    Act: Send request to /auth/me with fake signature token.
    Assert: HTTP 401 Unauthorized status.
    """
    fake_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwicm9sZSI6IkFkbWluIn0.TAMPERED_INVALID_SIGNATURE"
    resp = client.get("/auth/me", headers={"Authorization": f"Bearer {fake_token}"})
    assert resp.status_code == 401
