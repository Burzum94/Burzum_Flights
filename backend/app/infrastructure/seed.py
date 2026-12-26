import random
from app.core.database import get_db_connection
from app.core.security import get_password_hash

COLOMBIAN_CITIES = [
    "Bogotá", "Medellín (Rionegro)", "Cali (Palmira)", "Barranquilla (Soledad)", 
    "Cartagena", "Santa Marta", "Pereira", "Bucaramanga (Lebrija)", "Manizales", "Pasto"
]

FIRST_NAMES = ["Carlos", "Andrés", "María", "Alejandro", "Diana", "Juan", "Sofía", "Mateo", "Valentina", "Felipe", "Camila", "Daniel", "Lucía", "Santiago", "Valeria", "Sebastián", "Gabriela", "David", "Mariana", "Esteban"]
LAST_NAMES = ["Gómez", "Rodríguez", "López", "Martínez", "Pérez", "González", "Sánchez", "Ramírez", "Torres", "Díaz", "Vargas", "Rojas", "Mendoza", "Castillo", "Jiménez", "Ruiz", "Morales", "Ortiz", "Gutiérrez", "Castro"]

def seed_database():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM airlines WHERE code = 'BF'")
    airline = cursor.fetchone()

    if not airline:
        print("🌱 Sembrando datos corporativos de Colombia (Burzum Flights v2.0 Enterprise)...")
        
        # 1. Aerolínea
        cursor.execute("INSERT INTO airlines (code, name) VALUES ('BF', 'Burzum Flights')")
        airline_id = cursor.lastrowid

        # 2. Usuarios RBAC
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

        # 3. Flota: 10 Tipos de Aeronaves de Aviación Comercial Colombiana (Matrícula HK)
        aircrafts_data = [
            ('HK-5301X', 'Airbus A320-200', 180, 'OPERATIVO', 'Bogotá'),
            ('HK-5302X', 'Airbus A321neo', 220, 'OPERATIVO', 'Medellín (Rionegro)'),
            ('HK-5303X', 'Boeing 737-800', 189, 'OPERATIVO', 'Cali (Palmira)'),
            ('HK-5304X', 'Boeing 787-8 Dreamliner', 250, 'OPERATIVO', 'Cartagena'),
            ('HK-5305X', 'ATR 72-600', 70, 'OPERATIVO', 'Pereira'),
            ('HK-5306X', 'Airbus A330-300', 290, 'MANTENIMIENTO', 'Bogotá'),
            ('HK-5307X', 'Boeing 767-300F (Cargo)', 1, 'OPERATIVO', 'Barranquilla (Soledad)'),
            ('HK-5308X', 'Embraer E190', 106, 'OPERATIVO', 'Bucaramanga (Lebrija)'),
            ('HK-5309X', 'De Havilland Dash 8 Q400', 78, 'OPERATIVO', 'Santa Marta'),
            ('HK-5310X', 'Cessna Grand Caravan EX', 12, 'OPERATIVO', 'Manizales')
        ]
        for reg, model, cap, status, city in aircrafts_data:
            cursor.execute("""
                INSERT INTO aircrafts (registration, model, capacity, status, current_city, airline_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (reg, model, cap, status, city, airline_id))

        # 4. Tripulación Completa (Formato RAC con rangos exactos: PILOTO, COPILOTO, AUXILIAR)
        # 20 Capitanes (PILOTO)
        for i in range(1, 21):
            code = f"RAC-CAP-{i:03d}"
            name = f"Capitán {random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
            city = random.choice(COLOMBIAN_CITIES)
            cursor.execute("""
                INSERT INTO crews (employee_code, full_name, rank, status, current_city, airline_id)
                VALUES (?, ?, 'PILOTO', 'DISPONIBLE', ?, ?)
            """, (code, name, city, airline_id))

        # 20 Primeros Oficiales (COPILOTO)
        for i in range(1, 21):
            code = f"RAC-COP-{i:03d}"
            name = f"Copiloto {random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
            city = random.choice(COLOMBIAN_CITIES)
            cursor.execute("""
                INSERT INTO crews (employee_code, full_name, rank, status, current_city, airline_id)
                VALUES (?, ?, 'COPILOTO', 'DISPONIBLE', ?, ?)
            """, (code, name, city, airline_id))

        # 50 Auxiliares de Vuelo (AUXILIAR)
        for i in range(1, 51):
            code = f"RAC-AUX-{i:03d}"
            name = f"Auxiliar {random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
            city = random.choice(COLOMBIAN_CITIES)
            cursor.execute("""
                INSERT INTO crews (employee_code, full_name, rank, status, current_city, airline_id)
                VALUES (?, ?, 'AUXILIAR', 'DISPONIBLE', ?, ?)
            """, (code, name, city, airline_id))

        # 5. Vuelos de Prueba en Colombia
        flights_data = [
            ('BF-SKBO-SKRG', 'Bogotá', 'Medellín (Rionegro)', '2026-12-25 08:00:00', '2026-12-25 09:00:00', 'EN_VUELO', 1),
            ('BF-SKBO-SKCL', 'Bogotá', 'Cali (Palmira)', '2026-12-25 10:30:00', '2026-12-25 11:30:00', 'PROGRAMADO', 2),
            ('BF-SKRG-SKCG', 'Medellín (Rionegro)', 'Cartagena', '2026-12-25 12:00:00', '2026-12-25 13:15:00', 'EN_VUELO', 3),
            ('BF-SKBO-SKSM', 'Bogotá', 'Santa Marta', '2026-12-25 14:00:00', '2026-12-25 15:30:00', 'PROGRAMADO', 4)
        ]
        for f_num, orig, dest, dep, arr, status, ac_id in flights_data:
            cursor.execute("""
                INSERT INTO flights (flight_number, origin_city, destination_city, departure_time, arrival_time, status, aircraft_id, airline_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (f_num, orig, dest, dep, arr, status, ac_id, airline_id))
            
            flight_id = cursor.lastrowid
            cursor.execute("INSERT INTO flight_crews (flight_id, crew_id) VALUES (?, 1)", (flight_id,))
            cursor.execute("INSERT INTO flight_crews (flight_id, crew_id) VALUES (?, 21)", (flight_id,))
            cursor.execute("INSERT INTO flight_crews (flight_id, crew_id) VALUES (?, 41)", (flight_id,))
            cursor.execute("UPDATE crews SET status = 'EN_VUELO' WHERE id IN (1, 21, 41)")

        conn.commit()
        print("✅ Base de datos sembrada exitosamente con flota colombiana (HK), 90 tripulantes RAC y aeropuertos principales.")
    
    conn.close()

"""CREADO POR: BURZUM // Correo: lizcanogonzalo2010@gmail.com"""
