import sqlite3
import os
from contextlib import contextmanager
from app.core.config import settings

def get_db_connection():
    db_path = settings.DATABASE_PATH
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    # timeout alto para evitar bloqueos concurrentes, isolation_level=None para control transaccional explícito
    conn = sqlite3.connect(db_path, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;") # Write-Ahead Logging para robustez en concurrencia
    return conn

@contextmanager
def get_db_context():
    conn = get_db_connection()
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def init_db():
    with get_db_context() as conn:
        cursor = conn.cursor()
        
        # 1. Aerolíneas
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS airlines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL
        );
        """)

        # 2. Usuarios y Autenticación (RBAC)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin', 'operator', 'client')),
            airline_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (airline_id) REFERENCES airlines(id) ON DELETE SET NULL
        );
        """)

        # 3. Aeronaves (Flota)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS aircrafts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            registration TEXT UNIQUE NOT NULL,
            model TEXT NOT NULL,
            capacity INTEGER NOT NULL CHECK(capacity > 0),
            status TEXT NOT NULL CHECK(status IN ('OPERATIVO', 'MANTENIMIENTO')),
            current_city TEXT NOT NULL,
            airline_id INTEGER NOT NULL,
            FOREIGN KEY (airline_id) REFERENCES airlines(id) ON DELETE CASCADE
        );
        """)

        # 4. Tripulaciones
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS crews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_code TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            rank TEXT NOT NULL CHECK(rank IN ('PILOTO', 'COPILOTO', 'JEFE_CABINA', 'AUXILIAR')),
            status TEXT NOT NULL CHECK(status IN ('DISPONIBLE', 'EN_VUELO', 'DESCANSO')),
            current_city TEXT NOT NULL,
            airline_id INTEGER NOT NULL,
            FOREIGN KEY (airline_id) REFERENCES airlines(id) ON DELETE CASCADE
        );
        """)

        # 5. Vuelos
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS flights (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            flight_number TEXT UNIQUE NOT NULL,
            origin_city TEXT NOT NULL,
            destination_city TEXT NOT NULL,
            departure_time TIMESTAMP NOT NULL,
            arrival_time TIMESTAMP NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('PROGRAMADO', 'ABORDAJE', 'EN_VUELO', 'ATERRIZADO', 'RETRASADO', 'CANCELADO')),
            aircraft_id INTEGER NOT NULL,
            airline_id INTEGER NOT NULL,
            FOREIGN KEY (aircraft_id) REFERENCES aircrafts(id) ON DELETE RESTRICT,
            FOREIGN KEY (airline_id) REFERENCES airlines(id) ON DELETE CASCADE
        );
        """)

        # 6. Relación Vuelo - Tripulación (N:M)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS flight_crews (
            flight_id INTEGER NOT NULL,
            crew_id INTEGER NOT NULL,
            PRIMARY KEY (flight_id, crew_id),
            FOREIGN KEY (flight_id) REFERENCES flights(id) ON DELETE CASCADE,
            FOREIGN KEY (crew_id) REFERENCES crews(id) ON DELETE RESTRICT
        );
        """)

        # 7. Reservas de Pasajeros
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS reservations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_reference TEXT UNIQUE NOT NULL,
            flight_id INTEGER NOT NULL,
            client_id INTEGER NOT NULL,
            seat_number TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('CONFIRMADA', 'CANCELADA')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (flight_id) REFERENCES flights(id) ON DELETE CASCADE,
            FOREIGN KEY (client_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE(flight_id, seat_number)
        );
        """)

        # 8. Auditoría de Seguridad y Operaciones Críticas
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            action TEXT NOT NULL,
            details TEXT NOT NULL,
            ip_address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
        );
        """)

        # Índices recomendados
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_flights_cities ON flights(origin_city, destination_city);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_flights_status ON flights(status);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_aircrafts_status ON aircrafts(status, current_city);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_crews_status ON crews(status, current_city);")

"""CREADO POR: BURZUM // Correo: lizcanogonzalo2010@gmail.com"""

