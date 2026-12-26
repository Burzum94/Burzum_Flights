from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any

class IBaseRepository(ABC):
    @abstractmethod
    def get_by_id(self, id: int) -> Optional[Dict[str, Any]]:
        pass

    @abstractmethod
    def get_all(self) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def delete(self, id: int) -> bool:
        pass

class IAircraftRepository(IBaseRepository):
    @abstractmethod
    def get_by_registration(self, registration: str) -> Optional[Dict[str, Any]]:
        pass

    @abstractmethod
    def create(self, data: Dict[str, Any]) -> int:
        pass

    @abstractmethod
    def update(self, id: int, data: Dict[str, Any]) -> bool:
        pass

class ICrewRepository(IBaseRepository):
    @abstractmethod
    def get_by_code(self, employee_code: str) -> Optional[Dict[str, Any]]:
        pass

    @abstractmethod
    def create(self, data: Dict[str, Any]) -> int:
        pass

    @abstractmethod
    def update(self, id: int, data: Dict[str, Any]) -> bool:
        pass

class IFlightRepository(IBaseRepository):
    @abstractmethod
    def get_by_flight_number(self, flight_number: str) -> Optional[Dict[str, Any]]:
        pass

    @abstractmethod
    def create(self, data: Dict[str, Any], crew_ids: List[int]) -> int:
        pass

    @abstractmethod
    def update_status(self, id: int, status: str) -> bool:
        pass

    @abstractmethod
    def search(self, origin: Optional[str], destination: Optional[str], date: Optional[str]) -> List[Dict[str, Any]]:
        pass

class IUserRepository(IBaseRepository):
    @abstractmethod
    def get_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        pass

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        pass

    @abstractmethod
    def create(self, data: Dict[str, Any]) -> int:
        pass

class IReservationRepository(IBaseRepository):
    @abstractmethod
    def create(self, data: Dict[str, Any]) -> int:
        pass

    @abstractmethod
    def get_by_flight(self, flight_id: int) -> List[Dict[str, Any]]:
        pass

"""CREADO POR: BURZUM // Correo: lizcanogonzalo2010@gmail.com"""
