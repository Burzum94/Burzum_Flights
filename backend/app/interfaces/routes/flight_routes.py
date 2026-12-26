from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import Optional
from app.infrastructure.repositories import SQLiteFlightRepository, SQLiteAircraftRepository, SQLiteCrewRepository
from app.interfaces.schemas import FlightCreate, FlightStatusUpdate
from app.interfaces.dependencies import require_role, get_current_user

router = APIRouter(prefix="/flights", tags=["Gestión y Motor de Vuelos"])
flight_repo = SQLiteFlightRepository()
aircraft_repo = SQLiteAircraftRepository()
crew_repo = SQLiteCrewRepository()

@router.get("")
def search_flights(
    origin: Optional[str] = Query(None),
    destination: Optional[str] = Query(None),
    date: Optional[str] = Query(None)
):
    return flight_repo.search(origin, destination, date)

@router.get("/{id}")
def get_flight(id: int):
    flight = flight_repo.get_by_id(id)
    if not flight:
        raise HTTPException(status_code=404, detail="Vuelo no encontrado")
    return flight

@router.post("", status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_role(["admin"]))])
def create_flight(flight_in: FlightCreate):
    # 1. Validar que la aeronave exista y esté OPERATIVO
    aircraft = aircraft_repo.get_by_id(flight_in.aircraft_id)
    if not aircraft:
        raise HTTPException(status_code=404, detail="Aeronave no encontrada")
    
    if aircraft["status"] == "MANTENIMIENTO":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invariante de Mantenimiento Violada: Una aeronave en MANTENIMIENTO no puede ser asignada a un vuelo."
        )

    # 2. Invariante de Ubicación Geográfica
    if aircraft["current_city"] != flight_in.origin_city:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invariante Geográfica Violada: La aeronave se encuentra en '{aircraft['current_city']}' pero el vuelo sale desde '{flight_in.origin_city}'."
        )

    # 3. Invariante de Tripulación (Mínimo 1 Piloto y 1 Copiloto)
    pilots = 0
    copilots = 0
    for cid in flight_in.crew_ids:
        crew_member = crew_repo.get_by_id(cid)
        if not crew_member:
            raise HTTPException(status_code=404, detail=f"Tripulante con ID {cid} no encontrado")
        
        if crew_member["rank"] == "PILOTO":
            pilots += 1
        elif crew_member["rank"] == "COPILOTO":
            copilots += 1

    if pilots < 1 or copilots < 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invariante de Tripulación Violada: Todo vuelo requiere como mínimo 1 Piloto y 1 Copiloto activos."
        )

    flight_data = {
        "flight_number": flight_in.flight_number,
        "origin_city": flight_in.origin_city,
        "destination_city": flight_in.destination_city,
        "departure_time": flight_in.departure_time,
        "arrival_time": flight_in.arrival_time,
        "status": "PROGRAMADO",
        "aircraft_id": flight_in.aircraft_id,
        "airline_id": flight_in.airline_id
    }

    flight_id = flight_repo.create(flight_data, flight_in.crew_ids)
    return {"message": "Vuelo programado exitosamente con éxito", "id": flight_id}

@router.put("/{id}/status", dependencies=[Depends(require_role(["admin", "operator"]))])
def update_flight_status(id: int, status_in: FlightStatusUpdate):
    flight = flight_repo.get_by_id(id)
    if not flight:
        raise HTTPException(status_code=404, detail="Vuelo no encontrado")

    success = flight_repo.update_status(id, status_in.status)
    if not success:
        raise HTTPException(status_code=400, detail="No se pudo actualizar el estado del vuelo")
    
    return {"message": f"Estado del vuelo actualizado a {status_in.status} con éxito. Ubicaciones actualizadas atómicamente si aterriza."}

"""CREADO POR: BURZUM // Correo: lizcanogonzalo2010@gmail.com"""
