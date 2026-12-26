import random
from fastapi import APIRouter, Depends, HTTPException, status
from app.infrastructure.repositories import SQLiteReservationRepository, SQLiteFlightRepository
from app.interfaces.schemas import ReservationCreate
from app.interfaces.dependencies import require_role, get_current_user

router = APIRouter(prefix="/reservations", tags=["Reservas de Pasajeros"])
reservation_repo = SQLiteReservationRepository()
flight_repo = SQLiteFlightRepository()

@router.post("", status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_role(["client", "admin"]))])
def create_reservation(res_in: ReservationCreate, current_user: dict = Depends(get_current_user)):
    flight = flight_repo.get_by_id(res_in.flight_id)
    if not flight:
        raise HTTPException(status_code=404, detail="Vuelo no encontrado")

    # Invariante de Capacidad
    existing_reservations = reservation_repo.get_by_flight(res_in.flight_id)
    max_capacity = flight["aircraft_capacity"]

    if len(existing_reservations) >= max_capacity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invariante de Capacidad Violada: El vuelo ha alcanzado su capacidad máxima de {max_capacity} pasajeros."
        )

    # Verificar si el asiento ya está ocupado
    for r in existing_reservations:
        if r["seat_number"] == res_in.seat_number:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El asiento {res_in.seat_number} ya se encuentra reservado en este vuelo."
            )

    booking_ref = f"BF-BK-{random.randint(100000, 999999)}"
    reservation_data = {
        "booking_reference": booking_ref,
        "flight_id": res_in.flight_id,
        "client_id": current_user["id"],
        "seat_number": res_in.seat_number,
        "status": "CONFIRMADA"
    }

    res_id = reservation_repo.create(reservation_data)
    return {
        "message": "Reserva de asiento confirmada con éxito en Burzum Flights",
        "reservation_id": res_id,
        "booking_reference": booking_ref
    }

@router.get("/my", dependencies=[Depends(require_role(["client", "admin"]))])
def get_my_reservations(current_user: dict = Depends(get_current_user)):
    all_res = reservation_repo.get_all()
    user_res = [r for r in all_res if r["client_id"] == current_user["id"]]
    return user_res

"""CREADO POR: BURZUM // Correo: lizcanogonzalo2010@gmail.com"""
