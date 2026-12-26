import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Burzum Flights"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63388e9bb49"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440 # 24 horas
    DATABASE_PATH: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database.sqlite")

    class Config:
        case_sensitive = True

settings = Settings()

"""CREADO POR: BURZUM // Correo: lizcanogonzalo2010@gmail.com"""
