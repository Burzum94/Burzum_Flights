from pydantic import BaseModel, EmailStr
from typing import Optional, List

class UserLogin(BaseModel):
    username: str
    password: str

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: str # admin, operator, client

class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    username: str

class AircraftCreate(BaseModel):
    registration: str
    model: str
    capacity: int
    status: str # OPERATIVO, MANTENIMIENTO
    current_city: str
    airline_id: int = 1

class AircraftUpdate(BaseModel):
    registration: Optional[str] = None
    model: Optional[str] = None
    capacity: Optional[int] = None
    status: Optional[str] = None
    current_city: Optional[str] = None

class CrewCreate(BaseModel):
    employee_code: str
    full_name: str
    rank: str # PILOTO, COPILOTO, JEFE_CABINA, AUXILIAR
    status: str # DISPONIBLE, EN_VUELO, DESCANSO
    current_city: str
    airline_id: int = 1

class CrewUpdate(BaseModel):
    full_name: Optional[str] = None
    rank: Optional[str] = None
    status: Optional[str] = None
    current_city: Optional[str] = None

class FlightCreate(BaseModel):
    flight_number: str
    origin_city: str
    destination_city: str
    departure_time: str
    arrival_time: str
    aircraft_id: int
    crew_ids: List[int]
    airline_id: int = 1

class FlightStatusUpdate(BaseModel):
    status: str # PROGRAMADO, ABORDAJE, EN_VUELO, ATERRIZADO, RETRASADO, CANCELADO

class ReservationCreate(BaseModel):
    flight_id: int
    seat_number: str

"""CREADO POR: BURZUM // Correo: lizcanogonzalo2010@gmail.com"""
