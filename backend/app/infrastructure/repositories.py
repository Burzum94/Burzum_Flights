from app.core.database import get_db_context
from typing import List, Optional, Dict, Any

class SQLiteAircraftRepository:
    def get_by_id(self, id: int) -> Optional[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM aircrafts WHERE id = ?", (id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_all(self) -> List[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM aircrafts")
            return [dict(row) for row in cursor.fetchall()]

    def get_by_registration(self, registration: str) -> Optional[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM aircrafts WHERE registration = ?", (registration,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def create(self, data: Dict[str, Any]) -> int:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO aircrafts (registration, model, capacity, status, current_city, airline_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (data['registration'], data['model'], data['capacity'], data['status'], data['current_city'], data['airline_id']))
            return cursor.lastrowid

    def update(self, id: int, data: Dict[str, Any]) -> bool:
        with get_db_context() as conn:
            cursor = conn.cursor()
            fields = []
            values = []
            for key, value in data.items():
                fields.append(f"{key} = ?")
                values.append(value)
            values.append(id)
            cursor.execute(f"UPDATE aircrafts SET {', '.join(fields)} WHERE id = ?", values)
            return cursor.rowcount > 0

    def delete(self, id: int) -> bool:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM aircrafts WHERE id = ?", (id,))
            return cursor.rowcount > 0


class SQLiteCrewRepository:
    def get_by_id(self, id: int) -> Optional[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM crews WHERE id = ?", (id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_all(self) -> List[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM crews")
            return [dict(row) for row in cursor.fetchall()]

    def get_by_code(self, employee_code: str) -> Optional[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM crews WHERE employee_code = ?", (employee_code,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def create(self, data: Dict[str, Any]) -> int:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO crews (employee_code, full_name, rank, status, current_city, airline_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (data['employee_code'], data['full_name'], data['rank'], data['status'], data['current_city'], data['airline_id']))
            return cursor.lastrowid

    def update(self, id: int, data: Dict[str, Any]) -> bool:
        with get_db_context() as conn:
            cursor = conn.cursor()
            fields = []
            values = []
            for key, value in data.items():
                fields.append(f"{key} = ?")
                values.append(value)
            values.append(id)
            cursor.execute(f"UPDATE crews SET {', '.join(fields)} WHERE id = ?", values)
            return cursor.rowcount > 0

    def delete(self, id: int) -> bool:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM crews WHERE id = ?", (id,))
            return cursor.rowcount > 0


class SQLiteFlightRepository:
    def get_by_id(self, id: int) -> Optional[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT f.*, a.registration as aircraft_registration, a.model as aircraft_model, a.capacity as aircraft_capacity
                FROM flights f
                JOIN aircrafts a ON f.aircraft_id = a.id
                WHERE f.id = ?
            """, (id,))
            row = cursor.fetchone()
            if not row:
                return None
            flight = dict(row)
            
            cursor.execute("""
                SELECT c.* FROM crews c
                JOIN flight_crews fc ON c.id = fc.crew_id
                WHERE fc.flight_id = ?
            """, (id,))
            flight['crew'] = [dict(r) for r in cursor.fetchall()]
            return flight

    def get_all(self) -> List[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT f.*, a.registration as aircraft_registration, a.model as aircraft_model
                FROM flights f
                JOIN aircrafts a ON f.aircraft_id = a.id
            """)
            return [dict(row) for row in cursor.fetchall()]

    def get_by_flight_number(self, flight_number: str) -> Optional[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM flights WHERE flight_number = ?", (flight_number,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def create(self, data: Dict[str, Any], crew_ids: List[int]) -> int:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO flights (flight_number, origin_city, destination_city, departure_time, arrival_time, status, aircraft_id, airline_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data['flight_number'], data['origin_city'], data['destination_city'],
                data['departure_time'], data['arrival_time'], data['status'],
                data['aircraft_id'], data['airline_id']
            ))
            flight_id = cursor.lastrowid

            for crew_id in crew_ids:
                cursor.execute("INSERT INTO flight_crews (flight_id, crew_id) VALUES (?, ?)", (flight_id, crew_id))
                cursor.execute("UPDATE crews SET status = 'EN_VUELO' WHERE id = ?", (crew_id,))

            cursor.execute("UPDATE aircrafts SET status = 'OPERATIVO' WHERE id = ?", (data['aircraft_id'],))
            return flight_id

    def update_status(self, id: int, status: str) -> bool:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM flights WHERE id = ?", (id,))
            flight = cursor.fetchone()
            if not flight:
                return False

            cursor.execute("UPDATE flights SET status = ? WHERE id = ?", (status, id))
            
            if status == 'ATERRIZADO':
                dest = flight['destination_city']
                aircraft_id = flight['aircraft_id']
                cursor.execute("UPDATE aircrafts SET current_city = ? WHERE id = ?", (dest, aircraft_id))
                
                cursor.execute("""
                    UPDATE crews SET current_city = ?, status = 'DISPONIBLE'
                    WHERE id IN (SELECT crew_id FROM flight_crews WHERE flight_id = ?)
                """, (dest, id))

            return True

    def search(self, origin: Optional[str], destination: Optional[str], date: Optional[str]) -> List[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            query = """
                SELECT f.*, a.registration as aircraft_registration, a.model as aircraft_model, a.capacity as aircraft_capacity
                FROM flights f
                JOIN aircrafts a ON f.aircraft_id = a.id
                WHERE 1=1
            """
            params = []
            if origin:
                query += " AND f.origin_city LIKE ?"
                params.append(f"%{origin}%")
            if destination:
                query += " AND f.destination_city LIKE ?"
                params.append(f"%{destination}%")
            if date:
                query += " AND f.departure_time LIKE ?"
                params.append(f"{date}%")

            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def delete(self, id: int) -> bool:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM flights WHERE id = ?", (id,))
            return cursor.rowcount > 0


class SQLiteUserRepository:
    def get_by_id(self, id: int) -> Optional[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE id = ?", (id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_all(self) -> List[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, username, email, role, airline_id, created_at FROM users")
            return [dict(row) for row in cursor.fetchall()]

    def get_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def create(self, data: Dict[str, Any]) -> int:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (username, email, password_hash, role, airline_id)
                VALUES (?, ?, ?, ?, ?)
            """, (data['username'], data['email'], data['password_hash'], data['role'], data.get('airline_id', 1)))
            return cursor.lastrowid

    def delete(self, id: int) -> bool:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE id = ?", (id,))
            return cursor.rowcount > 0


class SQLiteReservationRepository:
    def get_by_id(self, id: int) -> Optional[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM reservations WHERE id = ?", (id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_all(self) -> List[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM reservations")
            return [dict(row) for row in cursor.fetchall()]

    def create(self, data: Dict[str, Any]) -> int:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO reservations (booking_reference, flight_id, client_id, seat_number, status)
                VALUES (?, ?, ?, ?, ?)
            """, (data['booking_reference'], data['flight_id'], data['client_id'], data['seat_number'], data['status']))
            return cursor.lastrowid

    def get_by_flight(self, flight_id: int) -> List[Dict[str, Any]]:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM reservations WHERE flight_id = ? AND status = 'CONFIRMADA'", (flight_id,))
            return [dict(row) for row in cursor.fetchall()]

    def delete(self, id: int) -> bool:
        with get_db_context() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM reservations WHERE id = ?", (id,))
            return cursor.rowcount > 0

"""CREADO POR: BURZUM // Correo: lizcanogonzalo2010@gmail.com"""

