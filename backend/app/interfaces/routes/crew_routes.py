from fastapi import APIRouter, Depends, HTTPException, status
from app.infrastructure.repositories import SQLiteCrewRepository
from app.interfaces.schemas import CrewCreate, CrewUpdate
from app.interfaces.dependencies import require_role

router = APIRouter(prefix="/crews", tags=["Gestión de Tripulaciones"])
crew_repo = SQLiteCrewRepository()

@router.get("", dependencies=[Depends(require_role(["admin", "operator"]))])
def get_crews():
    return crew_repo.get_all()

@router.post("", status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_role(["admin"]))])
def create_crew(crew: CrewCreate):
    existing = crew_repo.get_by_code(crew.employee_code)
    if existing:
        raise HTTPException(status_code=400, detail="Ya existe un tripulante con este código de empleado")
    
    crew_id = crew_repo.create(crew.dict())
    return {"message": "Tripulante registrado exitosamente", "id": crew_id}

@router.put("/{id}", dependencies=[Depends(require_role(["admin", "operator"]))])
def update_crew(id: int, crew_in: CrewUpdate):
    crew = crew_repo.get_by_id(id)
    if not crew:
        raise HTTPException(status_code=404, detail="Tripulante no encontrado")
    
    update_data = {k: v for k, v in crew_in.dict().items() if v is not None}
    crew_repo.update(id, update_data)
    return {"message": "Tripulante actualizado exitosamente"}

@router.delete("/{id}", dependencies=[Depends(require_role(["admin"]))])
def delete_crew(id: int):
    crew = crew_repo.get_by_id(id)
    if not crew:
        raise HTTPException(status_code=404, detail="Tripulante no encontrado")
    
    crew_repo.delete(id)
    return {"message": "Tripulante eliminado correctamente"}

"""CREADO POR: BURZUM // Correo: lizcanogonzalo2010@gmail.com"""
