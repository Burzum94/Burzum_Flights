# Burzum Flights - Sistema de Gestión y Control Aeronáutico

Plataforma corporativa y de control operacional de la aerolínea **Burzum Flights**, desarrollada bajo estrictos estándares de Arquitectura Limpia (Clean Architecture), principios SOLID, seguridad OWASP Top 10 y un diseño visual inmersivo ambientado en la aviación comercial.

## 🚀 Stack Tecnológico
- **Backend:** FastAPI (Python), Uvicorn, Pydantic, PyJWT, Passlib (Bcrypt).
- **Base de Datos:** SQLite con integridad estricta (`PRAGMA foreign_keys = ON`) y consultas 100% parametrizadas.
- **Frontend:** HTML5 semántico, CSS3 moderno (Variables CSS, Grid/Flexbox, diseño aeronáutico con paleta de azules oscuros y claros), JavaScript Vanilla (ES6+ modular).

---

## 🛠️ Instalación y Puesta en Marcha

### 1. Clonar o situarse en el directorio del proyecto
```bash
cd C:\Users\Usuario\Desktop\Burzum_Flights
```

### 2. Configurar el Entorno del Backend e Instalar Dependencias
```bash
cd backend
python -m venv venv
# En Windows (PowerShell):
.\venv\Scripts\Activate
# Instalar dependencias requeridas:
pip install -r requirements.txt
```

### 3. Iniciar el Servidor API FastAPI
```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
*Al arrancar, el sistema inicializa automáticamente la base de datos `database.sqlite` y ejecuta el script semilla (`seed.py`) con datos iniciales para Burzum Flights.*

---

## 👥 Credenciales por Defecto (Seed Data)

El sistema incluye usuarios preconfigurados para probar los distintos roles RBAC:

1. **Administrador:**
   - **Usuario:** `admin_burzum`
   - **Contraseña:** `Admin123*`
   - **Acceso:** Gestión integral de flota, tripulaciones, programación de vuelos y validación de invariantes aeronáuticas (`admin_dashboard.html`).

2. **Operador:**
   - **Usuario:** `operador_1`
   - **Contraseña:** `Operator123*`
   - **Acceso:** Panel de torre de control en tiempo real, ciclo de vida de vuelos y actualización atómica de ubicaciones post-vuelo (`operator_dashboard.html`).

3. **Cliente / Pasajero VIP:**
   - **Usuario:** `pasajero_vip`
   - **Contraseña:** `Client123*`
   - **Acceso:** Búsqueda de vuelos y reserva de asientos validando capacidad máxima de aeronaves (`client_portal.html`).

---

## ✈️ Reglas de Negocio y Principios SOLID Implementados

- **Invariante de Mantenimiento:** Una aeronave en estado `MANTENIMIENTO` no puede ser asignada a ningún vuelo.
- **Invariante Geográfica:** La ciudad actual de la aeronave debe coincidir exactamente con la ciudad de origen del vuelo programado.
- **Invariante de Tripulación:** Todo vuelo requiere estrictamente al menos 1 Piloto y 1 Copiloto activos sin solapamientos.
- **Transición Atómica Post-Vuelo:** Al actualizar un vuelo a `ATERRIZADO`, la ubicación actual de la aeronave y su tripulación se actualiza automáticamente a la ciudad de destino.
- **Invariante de Capacidad:** Las reservas de clientes no pueden exceder la capacidad máxima de pasajeros de la aeronave asignada.
