
import fastapi
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi import FastAPI
from fastapi import Depends, FastAPI, HTTPException, status, APIRouter
from pydantic import BaseModel
import structure.schemas as _schemas
import sqlalchemy.orm as orm
from sqlalchemy.orm import Session
from security.auth import oauth2_scheme
import main_services as _services

import jwt as _jwt

app = FastAPI()
router = APIRouter(prefix="/users", tags=["users"])


@router.post('/create')
async def create_user(user: _schemas.UserCreate, db: orm.session = fastapi.Depends(_services.get_database)):
    db_user = _services.get_user_by_email(user.email, db)
    if db_user:
        raise HTTPException(status_code=400, detail='Email already registered')
    return await _services.create_user(user, db)


@router.post('/create/client')
async def create_client_user(user: _schemas.ClientCreate, db: orm.session = fastapi.Depends(_services.get_database)):
    db_user = _services.get_user_by_email(user.email, db)
    if db_user:
        raise HTTPException(status_code=400, detail='Email already registered')
    return await _services.create_user(user, db)


@router.post('/create/restaurant')
async def create_restaurant_user(user: _schemas.RestaurantUserCreate, db: orm.session = fastapi.Depends(_services.get_database)):
    db_user = _services.get_user_by_email(user.email, db)
    if db_user:
        raise HTTPException(status_code=400, detail='Email already registered')
    return await _services.create_user(user, db)


@router.post("/login", response_model=_schemas.Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(_services.get_database)):
    user = _services.authenticate_user(form_data.username, form_data.password, db=db)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = _services.create_access_token({"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me", response_model=_schemas.UserRead)
def get_current_user_route(token: str = Depends(oauth2_scheme), db: Session = Depends(_services.get_database)):
    current_user = _services.get_current_user(token, db)
    return current_user