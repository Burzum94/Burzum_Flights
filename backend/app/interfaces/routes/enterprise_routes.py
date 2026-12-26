import random
from fastapi import APIRouter, Depends, HTTPException, status
from app.infrastructure.repositories import SQLiteAircraftRepository, SQLiteCrewRepository, SQLiteFlightRepository
from app.interfaces.schemas import AircraftCreate, AircraftUpdate
from app.interfaces.dependencies import require_role, get_current_user

router = APIRouter(tags=["Burzum Flights Enterprise v2.0"])
aircraft_repo = SQLiteAircraftRepository()
crew_repo = SQLiteCrewRepository()
flight_repo = SQLiteFlightRepository()

# ----------------------------------------------------
# 1. MÓDULO AEROPUERTOS DE COLOMBIA (Top 10)
# ----------------------------------------------------
COLOMBIAN_AIRPORTS = [
    {"icao": "SKBO", "iata": "BOG", "name": "Aeropuerto Internacional El Dorado", "city": "Bogotá", "lat": 4.70159, "lon": -74.1469},
    {"icao": "SKRG", "iata": "MDE", "name": "Aeropuerto Internacional José María Córdova", "city": "Medellín (Rionegro)", "lat": 6.16454, "lon": -75.4231},
    {"icao": "SKCL", "iata": "CLO", "name": "Aeropuerto Internacional Alfonso Bonilla Aragón", "city": "Cali (Palmira)", "lat": 3.54322, "lon": -76.3816},
    {"icao": "SKBQ", "iata": "BAQ", "name": "Aeropuerto Internacional Ernesto Cortissoz", "city": "Barranquilla (Soledad)", "lat": 10.8899, "lon": -74.7809},
    {"icao": "SKCG", "iata": "CTG", "name": "Aeropuerto Internacional Rafael Núñez", "city": "Cartagena", "lat": 10.4424, "lon": -75.5126},
    {"icao": "SKSM", "iata": "SMR", "name": "Aeropuerto Internacional Simón Bolívar", "city": "Santa Marta", "lat": 11.1198, "lon": -74.2302},
    {"icao": "SKPE", "iata": "PEI", "name": "Aeropuerto Internacional Matecaña", "city": "Pereira", "lat": 4.81298, "lon": -75.7388},
    {"icao": "SKBU", "iata": "BGA", "name": "Aeropuerto Internacional Palonegro", "city": "Bucaramanga (Lebrija)", "lat": 7.13322, "lon": -73.1853},
    {"icao": "SKMZ", "iata": "MZL", "name": "Aeropuerto La Nubia", "city": "Manizales", "lat": 5.03157, "lon": -75.4658},
    {"icao": "SKPS", "iata": "PSO", "name": "Aeropuerto San Luis", "city": "Ipiales / Pasto", "lat": 0.86016, "lon": -77.2905}
]

@router.get("/airports", tags=["Enterprise Colombia"])
def get_colombian_airports():
    return COLOMBIAN_AIRPORTS


# ----------------------------------------------------
# 2. MÓDULO SIMFAC / METAR / TAF EN TIEMPO REAL
# ----------------------------------------------------
@router.get("/metar/{icao}", tags=["Enterprise Colombia"])
def get_metar_taf(icao: str):
    icao_upper = icao.upper()
    airport = next((a for a in COLOMBIAN_AIRPORTS if a["icao"] == icao_upper), None)
    if not airport:
        raise HTTPException(status_code=404, detail="Aeropuerto no encontrado en el espacio aéreo colombiano")
    
    # Generador sintético realista de METAR/TAF para Colombia
    wind_dir = random.randint(120, 240)
    wind_spd = random.randint(6, 18)
    visibility = "9999" if random.random() > 0.1 else "4500"
    temp = random.randint(14, 32)
    dew = temp - random.randint(3, 7)
    qnh = random.randint(1011, 1024)
    
    metar_str = f"METAR {icao_upper} 251700Z {wind_dir:03d}{wind_spd:02d}KT {visibility} FEW020CB SCT030 {temp}/{dew} Q{qnh} RMK A3012 SIMFAC COLOMBIA"
    taf_str = f"TAF {icao_upper} 251630Z 2518/2618 {wind_dir:03d}{wind_spd:02d}KT 9999 SCT025 TEMPO 2521/2523 5000 TSRA BKN015CB"
    
    return {
        "icao": icao_upper,
        "airport_name": airport["name"],
        "city": airport["city"],
        "METAR": metar_str,
        "TAF": taf_str,
        "status": "VFR" if visibility == "9999" else "IFR",
        "timestamp": "2026-12-25T17:00:00Z"
    }


# ----------------------------------------------------
# 3. RADAR 2D DE VUELOS ("Burzum Radar 2D")
# ----------------------------------------------------
@router.get("/radar/flights", tags=["Enterprise Colombia"])
def get_radar_flights():
    flights = flight_repo.get_all()
    radar_data = []
    
    for f in flights:
        orig_city = f.get("origin_city", "Bogotá")
        dest_city = f.get("destination_city", "Medellín")
        
        orig = next((a for a in COLOMBIAN_AIRPORTS if a["city"].startswith(orig_city)), COLOMBIAN_AIRPORTS[0])
        dest = next((a for a in COLOMBIAN_AIRPORTS if a["city"].startswith(dest_city)), COLOMBIAN_AIRPORTS[1])
        
        # Simular interpolación en vuelo basada en estado
        status = f.get("status", "EN_VUELO")
        if status == "ATERRIZADO":
            lat, lon = dest["lat"], dest["lon"]
            heading = 0.0
            alt = 0
        elif status == "PROGRAMADO":
            lat, lon = orig["lat"], orig["lon"]
            heading = 90.0
            alt = 0
        else:
            # En vuelo: punto medio interpolado con leve variación
            lat = (orig["lat"] + dest["lat"]) / 2 + random.uniform(-0.2, 0.2)
            lon = (orig["lon"] + dest["lon"]) / 2 + random.uniform(-0.2, 0.2)
            heading = random.randint(0, 359)
            alt = random.randint(28000, 38000)
            
        radar_data.append({
            "flight_id": f.get("id"),
            "flight_number": f.get("flight_number"),
            "aircraft_registration": f.get("aircraft_registration", "HK-0000"),
            "aircraft_model": f.get("aircraft_model", "Airbus A320"),
            "origin": orig["city"],
            "destination": dest["city"],
            "status": status,
            "lat": lat,
            "lon": lon,
            "heading": heading,
            "altitude": alt,
            "speed_knots": 450 if status == "EN_VUELO" else 0
        })
    return radar_data


# ----------------------------------------------------
# 4. ENDPOINTS DE FLOTA (AIRCRAFT) CON VALIDACIÓN HK
# ----------------------------------------------------
@router.get("/aircrafts", tags=["Enterprise Colombia"])
def get_aircrafts():
    return aircraft_repo.get_all()

@router.post("/aircrafts", status_code=status.HTTP_201_CREATED, tags=["Enterprise Colombia"])
def create_aircraft(aircraft: AircraftCreate):
    # Validación de matrícula colombiana HK
    reg = aircraft.registration.upper()
    if not reg.startswith("HK"):
        raise HTTPException(
            status_code=400,
            detail="Validación RAC: Las aeronaves comerciales colombianas deben poseer matrícula que inicie con 'HK'."
        )
    
    existing = aircraft_repo.get_by_registration(reg)
    if existing:
        raise HTTPException(status_code=400, detail="Ya existe una aeronave con esta matrícula HK")
    
    data = aircraft.dict()
    data["registration"] = reg
    aircraft_id = aircraft_repo.create(data)
    return {"message": "Aeronave registrada con éxito", "id": aircraft_id}


# ----------------------------------------------------
# 5. ENDPOINTS DE TRIPULACIÓN (CREW) CON FORMATO RAC
# ----------------------------------------------------
@router.get("/crew", tags=["Enterprise Colombia"])
def get_crew():
    return crew_repo.get_all()

"""CREADO POR: BURZUM // Correo: lizcanogonzalo2010@gmail.com"""
