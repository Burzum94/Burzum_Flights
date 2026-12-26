# Burzum Flights v2.0 Enterprise Edition - Sistema Integral de Control Aeronáutico

Plataforma corporativa de alta disponibilidad y control operacional para la aerolínea **Burzum Flights**, desarrollada bajo estrictos estándares de **Clean Architecture (4 Capas)**, cumplimiento **SOLID**, normativas aeronáuticas colombianas (**RAC**), seguridad robusta y monitoreo en tiempo real.

---

## 🏛️ Arquitectura Estricta de 4 Capas (Clean Architecture)

El sistema se encuentra desacoplado en cuatro capas desacopladas que cumplen rigurosamente con los principios SOLID:

1. **Domain (`app/domain/`)**: Contiene las entidades de negocio puras, reglas invariantes y contratos de interfaces abstractas (`IBaseRepository`, `IAircraftRepository`, `ICrewRepository`, `IFlightRepository`).
2. **Use Cases (`app/use_cases/`)**: Casos de uso de la aplicación y lógica de orquestación de servicios aeronáuticos.
3. **Interfaces (`app/interfaces/`)**: Controladores REST FastAPI, esquemas Pydantic para validación estricta de datos de entrada/salida y dependencias de inyección/RBAC.
4. **Infrastructure (`app/infrastructure/`)**: Adaptadores de persistencia SQLite de alta robustez (WAL mode), migraciones, scripts de siembra (seeders) y pasarelas externas.

---

## 🇨🇴 Seeding Corporativo de Colombia

El sistema inicializa automáticamente la base de datos con:
- **10 Aeropuertos Principales de Colombia**: Incluyendo El Dorado (`SKBO`), José María Córdova (`SKRG`), Alfonso Bonilla Aragón (`SKCL`), Ernesto Cortissoz (`SKBQ`), Rafael Núñez (`SKCG`), Simón Bolívar (`SKSM`), Matecaña (`SKPE`), Palonegro (`SKBU`), La Nubia (`SKMZ`) y San Luis (`SKPS`).
- **10 Tipos de Aeronaves de Aviación Comercial Colombiana**: Flota corporativa registrada bajo estrictas matrículas colombianas **HK** (ej. `HK-5301X`, `HK-5302X`, `HK-5303X`, etc.).
- **Tripulación Completa (Formato RAC)**: 90 tripulantes profesionales distribuidos en 20 Capitanes (`RAC-CAP-xxx`), 20 Primeros Oficiales (`RAC-COP-xxx`) y 50 Auxiliares de Vuelo (`RAC-AUX-xxx`).

---

## 🛰️ Módulos Especializados v2.0

1. **SIMFAC / METAR / TAF en Tiempo Real (`/api/v1/metar/{icao}`)**: Generación y consulta de condiciones meteorológicas en tiempo real para aeropuertos del espacio aéreo colombiano.
2. **Burzum Radar 2D (`/api/v1/radar/flights`)**: Radar de seguimiento de vuelos en tiempo real con coordenadas geográficas de la red aeroportuaria colombiana, altitud, rumbo y velocidad, optimizado para integración con Leaflet.js y actualizaciones cada 2 segundos.
3. **Validaciones de Aeronavegabilidad RAC**: Verificación estricta de prefijos `HK` en aeronaves y cumplimiento de asignación operativa.

---

## 🚀 Instalación y Pruebas Automatizadas (>85% Cobertura)

### 1. Activar entorno virtual e instalar dependencias
```bash
cd backend
python -m venv venv
.\venv\Scripts\Activate
pip install -r requirements.txt
```

### 2. Ejecutar la suite completa de tests automatizados con Pytest
```bash
python -m pytest --cov=app -v
```

### 3. Iniciar el Servidor Uvicorn
```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
*La documentación interactiva Swagger completa está disponible en: `http://127.0.0.1:8000/docs`*

---
**CREADO POR: BURZUM // Correo: lizcanogonzalo2010@gmail.com**
