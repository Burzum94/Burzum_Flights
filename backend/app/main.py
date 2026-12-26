from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import init_db
from app.infrastructure.seed import seed_database
from app.interfaces.routes import auth_routes, aircraft_routes, crew_routes, flight_routes, portal_routes, enterprise_routes

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Sistema de Gestión y Control Aeronáutico de Burzum Flights"
)

# Configuración CORS segura
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # En producción restringir dominios exactos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializar Base de Datos y Semilla al arrancar
@app.on_event("startup")
def startup_event():
    init_db()
    seed_database()

# Registrar Routers de la API REST
app.include_router(auth_routes.router, prefix=settings.API_V1_STR)
app.include_router(aircraft_routes.router, prefix=settings.API_V1_STR)
app.include_router(crew_routes.router, prefix=settings.API_V1_STR)
app.include_router(flight_routes.router, prefix=settings.API_V1_STR)
app.include_router(portal_routes.router, prefix=settings.API_V1_STR)
app.include_router(enterprise_routes.router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "airline": "Burzum Flights",
        "system": "Sistema de Control y Gestión Aeronáutica",
        "status": "OPERATIVO",
        "docs": "/docs"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "airline": "Burzum Flights"}

"""CREADO POR: BURZUM // Correo: lizcanogonzalo2010@gmail.com"""

