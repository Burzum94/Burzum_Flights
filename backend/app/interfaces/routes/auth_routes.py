from fastapi import APIRouter, Depends, HTTPException, status, Body
from fastapi.security import OAuth2PasswordRequestForm
from app.infrastructure.repositories import SQLiteUserRepository
from app.core.security import verify_password, get_password_hash, create_access_token
from app.interfaces.schemas import UserCreate, Token
from app.interfaces.dependencies import get_current_user, require_role

router = APIRouter(prefix="/auth", tags=["Autenticación y Seguridad"])
user_repo = SQLiteUserRepository()

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = user_repo.get_by_username(form_data.username)
    if not user or not verify_password(form_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user["username"], "role": user["role"]})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user["role"],
        "username": user["username"]
    }

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate):
    existing = user_repo.get_by_username(user_in.username)
    if existing:
        raise HTTPException(status_code=400, detail="El nombre de usuario ya está registrado")
    
    existing_email = user_repo.get_by_email(user_in.email)
    if existing_email:
        raise HTTPException(status_code=400, detail="El correo electrónico ya está registrado")

    hashed_pw = get_password_hash(user_in.password)
    user_data = {
        "username": user_in.username,
        "email": user_in.email,
        "password_hash": hashed_pw,
        "role": user_in.role,
        "airline_id": 1
    }
    user_id = user_repo.create(user_data)
    return {"message": "Usuario registrado exitosamente en Burzum Flights", "user_id": user_id}

@router.get("/me")
def get_me(current_user: dict = Depends(get_current_user)):
    return {
        "id": current_user["id"],
        "username": current_user["username"],
        "email": current_user["email"],
        "role": current_user["role"]
    }

@router.get("/users", dependencies=[Depends(require_role(["admin"]))])
def list_users():
    return user_repo.get_all()

"""CREADO POR: BURZUM // Correo: lizcanogonzalo2010@gmail.com"""
