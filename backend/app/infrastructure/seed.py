import random
from app.core.database import get_db_connection
from app.core.security import get_password_hash

def seed_database():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Verificar si ya existe la aerolínea Burzum Flights
    cursor.execute("SELECT id FROM airlines WHERE code = 'BF'")
    airline = cursor.fetchone()

    if not airline:
        print("🌱 Sembrando datos iniciales para Burzum Flights...")
        
        # 1. Aerolínea
        cursor.execute("INSERT INTO airlines (code, name) VALUES ('BF', 'Burzum Flights')")
        airline_id = cursor.lastrowid

        # 2. Usuarios Iniciales (Admin, Operator, Client)
        admin_pass = get_password_hash("Admin123*")
        operator_pass = get_password_hash("Operator123*")
        client_pass = get_password_hash("Client123*")

        cursor.execute("""
            INSERT INTO users (username, email, password_hash, role, airline_id)
            VALUES ('admin_burzum', 'admin@burzumflights.com', ?, 'admin', ?)
        """, (admin_pass, airline_id))

        cursor.execute("""
            INSERT INTO users (username, email, password_hash, role, airline_id)
            VALUES ('operador_1', 'operator@burzumflights.com', ?, 'operator', ?)
        """, (operator_pass, airline_id))

        cursor.execute("""
            INSERT INTO users (username, email, password_hash, role, airline_id)
            VALUES ('pasajero_vip', 'client@burzumflights.com', ?, 'client', ?)
        """, (client_pass, airline_id))

        # 3. Aeronaves (Flota)
        aircrafts_data = [
            ('BF-A320-01', 'Airbus A320', 150, 'OPERATIVO', 'Madrid'),
            ('BF-B737-02', 'Boeing 737-800', 180, 'OPERATIVO', 'Barcelona'),
            ('BF-A350-03', 'Airbus A350', 300, 'OPERATIVO', 'Londres'),
            ('BF-AT72-04', 'ATR 72-600', 70, 'MANTENIMIENTO', 'Paris')
        ]
        for reg, model, cap, status, city in aircrafts_data:
            cursor.execute("""
                INSERT INTO aircrafts (registration, model, capacity, status, current_city, airline_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (reg, model, cap, status, city, airline_id))

        # 4. Tripulaciones
        crews_data = [
            ('CREW-P01', 'Capitán Alaric Vance', 'PILOTO', 'DISPONIBLE', 'Madrid'),
            ('CREW-P02', 'Comandante Elenor Rigby', 'PILOTO', 'DISPONIBLE', 'Barcelona'),
            ('CREW-CP01', 'Copiloto Julian Karras', 'COPILOTO', 'DISPONIBLE', 'Madrid'),
            ('CREW-CP02', 'Copiloto Morgana Le Fay', 'COPILOTO', 'DISPONIBLE', 'Barcelona'),
            ('CREW-JC01', 'Jefe Cabina Thalia Grace', 'JEFE_CABINA', 'DISPONIBLE', 'Madrid'),
            ('CREW-AX01', 'Auxiliar Liam Gallagher', 'AUXILIAR', 'DISPONIBLE', 'Madrid'),
            ('CREW-AX02', 'Auxiliar Natasha Romanoff', 'AUXILIAR', 'DISPONIBLE', 'Barcelona')
        ]
        for code, name, rank, status, city in crews_data:
            cursor.execute("""
                INSERT INTO crews (employee_code, full_name, rank, status, current_city, airline_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (code, name, rank, status, city, airline_id))

        # 5. Vuelos de Ejemplo
        flights_data = [
            ('BF-101', 'Madrid', 'Barcelona', '2026-06-01 08:00:00', '2026-06-01 09:15:00', 'PROGRAMADO', 1),
            ('BF-202', 'Barcelona', 'Londres', '2026-06-02 10:30:00', '2026-06-02 12:00:00', 'PROGRAMADO', 2),
            ('BF-303', 'Londres', 'Paris', '2026-06-03 14:00:00', '2026-06-03 15:15:00', 'PROGRAMADO', 3)
        ]
        for f_num, orig, dest, dep, arr, status, ac_id in flights_data:
            cursor.execute("""
                INSERT INTO flights (flight_number, origin_city, destination_city, departure_time, arrival_time, status, aircraft_id, airline_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (f_num, orig, dest, dep, arr, status, ac_id, airline_id))
            
            flight_id = cursor.lastrowid
            # Asignar tripulación inicial (Piloto 1 y Copiloto 1 por ejemplo)
            cursor.execute("INSERT INTO flight_crews (flight_id, crew_id) VALUES (?, 1)", (flight_id,))
            cursor.execute("INSERT INTO flight_crews (flight_id, crew_id) VALUES (?, 3)", (flight_id,))
            cursor.execute("UPDATE crews SET status = 'EN_VUELO' WHERE id IN (1, 3)")

        conn.commit()
        print("✅ Base de datos sembrada exitosamente con datos de Burzum Flights.")
    
    conn.close()
