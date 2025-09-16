from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from fastapi.responses import Response

from structure.schemas import RestaurantCreate, RestaurantRead, Token, RestaurantLogin
from structure.models import Restaurant
from utils import create_access_token, verify_password, get_current_restaurant
from restaurant_services import (
    create_restaurant,
    get_restaurant_by_email,
    update_restaurant_by_email,
    delete_restaurant_by_email,
    list_all_restaurants,
    get_restaurant_by_id,
    get_restaurant_orders,
    get_restaurant_menu,
    get_restaurant_staff,
    get_restaurant_inventory,
    get_restaurant_analytics
)
from main_services import get_database

router = APIRouter(
    prefix="/restaurants",
    tags=["Restaurants Auth"],
)

# Route OPTIONS pour gérer les preflight requests CORS
@router.options("/login")
async def options_login():
    return Response(
        status_code=200,
        headers={
            "Access-Control-Allow-Origin": "http://localhost:3000",
            "Access-Control-Allow-Methods": "POST, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type, Authorization",
            "Access-Control-Allow-Credentials": "true",
        }
    )

@router.post("/", response_model=RestaurantRead, status_code=status.HTTP_201_CREATED)
def register_restaurant(restaurant: RestaurantCreate, db: Session = Depends(get_database)):
    existing_restaurant = get_restaurant_by_email(db, restaurant.email)
    if existing_restaurant:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un restaurant avec cet email existe déjà.",
        )
    return create_restaurant(db, restaurant)

@router.get("/", response_model=list[RestaurantRead])
def get_all_restaurants_list(db: Session = Depends(get_database)):
    return list_all_restaurants(db)

@router.post("/login", response_model=Token)
def login_restaurant(credentials: RestaurantLogin, db: Session = Depends(get_database)):
    # Vérifier d'abord si l'utilisateur existe et est de type restaurant
    restaurant = get_restaurant_by_email(db, credentials.email)
    if not restaurant:
        raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect, ou compte non autorisé pour les restaurants")
    
    # Vérifier le mot de passe
    if not verify_password(credentials.password, restaurant.owner.hashed_password):
        raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect")
    
    access_token = create_access_token(data={"sub": restaurant.owner.email}, expires_delta=timedelta(minutes=60))
    return {"access_token": access_token, "token_type": "bearer"}

# IMPORTANT: /me doit être défini AVANT /{email} pour éviter les conflits
@router.get("/me", response_model=RestaurantRead)
def get_current_restaurant_info(current_restaurant: Restaurant = Depends(get_current_restaurant)):
    """Récupérer les informations du restaurant connecté"""
    return current_restaurant

@router.get("/{restaurant_id}", response_model=RestaurantRead)
def read_restaurant_by_id(restaurant_id: int, db: Session = Depends(get_database)):
    restaurant = get_restaurant_by_id(db, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    return restaurant

@router.put("/{restaurant_id}", response_model=RestaurantRead)
def update_restaurant(restaurant_id: int, restaurant_data: RestaurantCreate, db: Session = Depends(get_database)):
    updated = update_restaurant_by_email(db, restaurant_data)
    if not updated:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    return updated

@router.delete("/{restaurant_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_restaurant(restaurant_id: int, db: Session = Depends(get_database)):
    success = delete_restaurant_by_email(db, restaurant_id)
    if not success:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    return

# === Restaurant Management Endpoints ===

@router.get("/{restaurant_id}/orders")
def get_restaurant_orders_endpoint(restaurant_id: int, db: Session = Depends(get_database)):
    """Récupérer les commandes d'un restaurant"""
    return get_restaurant_orders(db, restaurant_id)

@router.get("/{restaurant_id}/menu")
def get_restaurant_menu_endpoint(restaurant_id: int, db: Session = Depends(get_database)):
    """Récupérer le menu d'un restaurant"""
    return get_restaurant_menu(db, restaurant_id)

@router.get("/{restaurant_id}/staff")
def get_restaurant_staff_endpoint(restaurant_id: int, db: Session = Depends(get_database)):
    """Récupérer le personnel d'un restaurant"""
    return get_restaurant_staff(db, restaurant_id)

@router.get("/{restaurant_id}/inventory")
def get_restaurant_inventory_endpoint(restaurant_id: int, db: Session = Depends(get_database)):
    """Récupérer l'inventaire d'un restaurant"""
    return get_restaurant_inventory(db, restaurant_id)

@router.get("/{restaurant_id}/analytics")
def get_restaurant_analytics_endpoint(restaurant_id: int, db: Session = Depends(get_database)):
    """Récupérer les analyses d'un restaurant"""
    return get_restaurant_analytics(db, restaurant_id) 