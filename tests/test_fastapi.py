import pytest
fastapi = pytest.importorskip("fastapi")
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_parse_job_empty():
    response = client.post("/parse-job", json={"text": ""})
    assert response.status_code == 400
    
def test_parse_job_valid():
    response = client.post("/parse-job", json={"text": "Required Python, Preferred AWS"})
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
