from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app


def create_user(client: TestClient, phone: str = "+919999000001") -> str:
    # OTP is deliberately not returned by the production-shaped API; mock only the generator for a deterministic test.
    with patch("app.routes.secrets.randbelow", return_value=123456):
        assert client.post("/api/auth/register", json={"phone": phone}).status_code == 202
    response = client.post("/api/auth/verify-otp", json={"phone": phone, "otp": "123456", "pin": "1234", "name": "Asha"})
    assert response.status_code == 200
    return response.json()["token"]


def test_login_profile_eligible_and_saved_flow():
    with TestClient(app) as client:
        token = create_user(client)
        headers = {"Authorization": f"Bearer {token}"}
        response = client.put("/api/user/profile", headers=headers, json={"name": "Asha", "age": 22, "gender": "female", "state": "Tamil Nadu", "occupation": "Student", "annual_income": 200000, "tags": ["student"]})
        assert response.status_code == 200
        assert client.post("/api/auth/login", json={"phone": "+919999000001", "pin": "1234"}).status_code == 200
        eligible = client.get("/api/schemes/eligible", headers=headers).json()
        assert eligible["total"] >= 1
        scheme_id = eligible["items"][0]["id"]
        assert client.post("/api/user/saved-schemes", headers=headers, json={"scheme_id": scheme_id}).json()["saved"] is True
        assert client.put(f"/api/user/saved-schemes/{scheme_id}", headers=headers, json={"application_status": "applied"}).status_code == 200
        saved = client.get("/api/user/saved-schemes", headers=headers).json()["items"]
        assert saved[0]["application_status"] == "applied"


def test_profile_accepts_display_case_gender():
    with TestClient(app) as client:
        token = create_user(client, "+919999000003")
        response = client.put("/api/user/profile", headers={"Authorization": f"Bearer {token}"}, json={"name": "Arjun", "age": 18, "gender": "Male", "state": "Tamil Nadu", "occupation": "Worker", "annual_income": 100000, "tags": ["student", "disabled"]})
        assert response.status_code == 200
        assert response.json()["user"]["gender"] == "male"
