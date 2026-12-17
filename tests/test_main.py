from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "mensaje": "Sistema de Gestión de Turnos",
        "version": "1.0.0",
    }