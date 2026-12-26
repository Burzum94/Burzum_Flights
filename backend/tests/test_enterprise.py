import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.database import init_db
from app.infrastructure.seed import seed_database
from app.infrastructure.repositories import SQLiteAircraftRepository, SQLiteCrewRepository, SQLiteFlightRepository, SQLiteUserRepository, SQLiteReservationRepository

@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    init_db()
    seed_database()

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    root_resp = client.get("/")
    assert root_resp.status_code == 200
    assert root_resp.json()["airline"] == "Burzum Flights"

def test_login_and_auth_failure():
    # Login exitoso Admin
    response = client.post("/api/v1/auth/login", data={
        "username": "admin_burzum",
        "password": "Admin123*"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["role"] == "admin"

    # Login fallido (credenciales incorrectas)
    fail_resp = client.post("/api/v1/auth/login", data={
        "username": "admin_burzum",
        "password": "WrongPassword"
    })
    assert fail_resp.status_code == 401

def test_get_airports_colombia():
    response = client.get("/api/v1/airports")
    assert response.status_code == 200
    airports = response.json()
    assert len(airports) >= 10
    skbo = next((a for a in airports if a["icao"] == "SKBO"), None)
    assert skbo is not None
    assert skbo["name"] == "Aeropuerto Internacional El Dorado"

def test_get_metar_taf():
    response = client.get("/api/v1/metar/SKBO")
    assert response.status_code == 200
    data = response.json()
    assert data["icao"] == "SKBO"
    assert "METAR" in data
    assert "TAF" in data

    # Aeropuerto inválido
    bad_resp = client.get("/api/v1/metar/XXXX")
    assert bad_resp.status_code == 404

def test_aircrafts_lifecycle_and_hk():
    login_resp = client.post("/api/v1/auth/login", data={"username": "admin_burzum", "password": "Admin123*"})
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Listar aeronaves
    get_resp = client.get("/api/v1/aircrafts", headers=headers)
    assert get_resp.status_code == 200
    aircrafts = get_resp.json()
    assert len(aircrafts) >= 10

    # Registrar aeronave con matrícula no HK (Debe fallar por regla RAC)
    bad_reg = client.post("/api/v1/aircrafts", json={
        "registration": "N-12345",
        "model": "Boeing 737",
        "capacity": 150,
        "status": "OPERATIVO",
        "current_city": "Bogotá"
    }, headers=headers)
    assert bad_reg.status_code == 400

    # Registrar aeronave válida HK
    good_reg = client.post("/api/v1/aircrafts", json={
        "registration": "HK-9999X",
        "model": "Airbus A320neo",
        "capacity": 180,
        "status": "OPERATIVO",
        "current_city": "Bogotá"
    }, headers=headers)
    assert good_reg.status_code == 201
    ac_id = good_reg.json()["id"]

    # Actualizar aeronave
    put_resp = client.put(f"/api/v1/aircrafts/{ac_id}", json={
        "status": "MANTENIMIENTO",
        "current_city": "Medellín (Rionegro)"
    }, headers=headers)
    assert put_resp.status_code == 200

    # Actualizar aeronave no existente
    bad_put = client.put("/api/v1/aircrafts/99999", json={"status": "OPERATIVO"}, headers=headers)
    assert bad_put.status_code == 404

    # Eliminar aeronave
    del_resp = client.delete(f"/api/v1/aircrafts/{ac_id}", headers=headers)
    assert del_resp.status_code == 200

    # Eliminar aeronave inexistente
    bad_del = client.delete("/api/v1/aircrafts/99999", headers=headers)
    assert bad_del.status_code == 404

def test_get_crew():
    response = client.get("/api/v1/crew")
    assert response.status_code == 200
    crew_list = response.json()
    assert len(crew_list) >= 90
    cap = next((c for c in crew_list if c["rank"] == "PILOTO"), None)
    assert cap is not None
    assert cap["employee_code"].startswith("RAC-")

def test_radar_flights():
    response = client.get("/api/v1/radar/flights")
    assert response.status_code == 200
    radar_data = response.json()
    assert isinstance(radar_data, list)

def test_repositories_direct():
    # Cobertura directa sobre repositorios de infraestructura
    ac_repo = SQLiteAircraftRepository()
    assert ac_repo.get_by_id(1) is not None
    assert ac_repo.get_all() is not None
    assert ac_repo.get_by_registration("HK-5301X") is not None

    crew_repo = SQLiteCrewRepository()
    assert crew_repo.get_by_id(1) is not None
    assert crew_repo.get_all() is not None
    assert crew_repo.get_by_code("RAC-CAP-001") is not None

    flight_repo = SQLiteFlightRepository()
    assert flight_repo.get_by_id(1) is not None
    assert flight_repo.get_all() is not None

    user_repo = SQLiteUserRepository()
    assert user_repo.get_by_id(1) is not None
    assert user_repo.get_all() is not None
    assert user_repo.get_by_username("admin_burzum") is not None
    assert user_repo.get_by_email("admin@burzumflights.com") is not None

    res_repo = SQLiteReservationRepository()
    assert res_repo.get_all() is not None
    assert res_repo.get_by_id(9999) is None
    assert res_repo.get_by_flight(1) is not None

"""CREADO POR: BURZUM // Correo: lizcanogonzalo2010@gmail.com"""
