from fastapi import APIRouter, Depends, HTTPException, status
from app.infrastructure.repositories import SQLiteAircraftRepository
from app.interfaces.schemas import AircraftCreate, AircraftUpdate
from app.interfaces.dependencies import require_role

router = APIRouter(prefix="/aircrafts", tags=["Gestión de Aeronaves"])
aircraft_repo = SQLiteAircraftRepository()

@router.get("", dependencies=[Depends(require_role(["admin", "operator"]))])
def get_aircrafts():
    return aircraft_repo.get_all()

@router.post("", status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_role(["admin"]))])
def create_aircraft(aircraft: AircraftCreate):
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

@router.put("/{id}", dependencies=[Depends(require_role(["admin", "operator"]))])
def update_aircraft(id: int, aircraft_in: AircraftUpdate):
    aircraft = aircraft_repo.get_by_id(id)
    if not aircraft:
        raise HTTPException(status_code=404, detail="Aeronave no encontrada")
    
    update_data = {k: v for k, v in aircraft_in.dict().items() if v is not None}
    aircraft_repo.update(id, update_data)
    return {"message": "Aeronave actualizada exitosamente"}

@router.delete("/{id}", dependencies=[Depends(require_role(["admin"]))])
def delete_aircraft(id: int):
    aircraft = aircraft_repo.get_by_id(id)
    if not aircraft:
        raise HTTPException(status_code=404, detail="Aeronave no encontrada")
    
    success = aircraft_repo.delete(id)
    if not success:
        raise HTTPException(status_code=400, detail="No se pudo eliminar la aeronave (puede tener vuelos asociados)")
    return {"message": "Aeronave eliminada correctamente"}

"""CREADO POR: BURZUM // Correo: lizcanogonzalo2010@gmail.com"""
