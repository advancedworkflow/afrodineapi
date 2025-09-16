from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from fastapi.responses import Response

from structure.schemas import AdminCreate, AdminRead, Token, AdminLogin, ComplaintRead, UserRead, RestaurantRead, DishRead, OrderRead
from structure.models import Admin
from utils import create_access_token, verify_password, get_current_admin
from admin_services import (
    create_admin,
    get_admin_by_email,
    update_admin_by_email,
    delete_admin_by_email,
    list_all_admins,
    suspend_user_by_id,
    delete_user_by_id,
    list_all_users,
    suspend_restaurant_by_id,
    delete_restaurant_by_id,
    list_all_restaurants,
    suspend_dish_by_id,
    delete_dish_by_id,
    list_all_dishes,
    delete_order_by_id,
    list_all_orders,
    resolve_complaint_by_id,
    list_all_complaints,
    get_dashboard_stats,
)
from main_services import get_database

router = APIRouter(
    prefix="/admins",
    tags=["Admins"],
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

@router.post("/", response_model=AdminRead, status_code=status.HTTP_201_CREATED)
def register_admin(admin: AdminCreate, db: Session = Depends(get_database)):
    existing_admin = get_admin_by_email(db, admin.email)
    if existing_admin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An admin with this email already exists.",
        )
    return create_admin(db, admin)

@router.get("/", response_model=list[AdminRead])
def get_all_admins(db: Session = Depends(get_database)):
    return list_all_admins(db)

@router.post("/login", response_model=Token)
def login_admin(credentials: AdminLogin, db: Session = Depends(get_database)):
    admin = get_admin_by_email(db, credentials.email)
    if not admin or not verify_password(credentials.password, admin.hashed_password):
        raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect")
    access_token = create_access_token(data={"sub": admin.email}, expires_delta=timedelta(minutes=60))
    return {"access_token": access_token, "token_type": "bearer"}

# IMPORTANT: /me doit être défini AVANT /{email} pour éviter les conflits
@router.get("/me", response_model=AdminRead)
def get_current_admin_info(current_admin: Admin = Depends(get_current_admin)):
    """Récupérer les informations de l'admin connecté"""
    return current_admin

@router.put("/{email}", response_model=AdminRead)
def update_admin(email: str, admin_data: AdminCreate, db: Session = Depends(get_database)):
    updated = update_admin_by_email(db, email, admin_data)
    if not updated:
        raise HTTPException(status_code=404, detail="Admin not found.")
    return updated

@router.delete("/{email}", status_code=status.HTTP_204_NO_CONTENT)
def delete_admin(email: str, db: Session = Depends(get_database)):
    success = delete_admin_by_email(db, email)
    if not success:
        raise HTTPException(status_code=404, detail="Admin not found.")
    return

# === Super Admin Additional Routes ===

@router.get("/users", response_model=list[UserRead])
def get_users(db: Session = Depends(get_database)):
    return list_all_users(db)

@router.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: int, db: Session = Depends(get_database)):
    if not delete_user_by_id(db, user_id):
        raise HTTPException(404, detail="User not found")

@router.put("/users/{user_id}/suspend")
def suspend_user(user_id: int, db: Session = Depends(get_database)):
    if not suspend_user_by_id(db, user_id):
        raise HTTPException(404, detail="User not found")

@router.get("/restaurants", response_model=list[RestaurantRead])
def get_restaurants(db: Session = Depends(get_database)):
    return list_all_restaurants(db)

@router.delete("/restaurants/{restaurant_id}", status_code=204)
def delete_restaurant(restaurant_id: int, db: Session = Depends(get_database)):
    if not delete_restaurant_by_id(db, restaurant_id):
        raise HTTPException(404, detail="Restaurant not found")

@router.put("/restaurants/{restaurant_id}/suspend")
def suspend_restaurant(restaurant_id: int, db: Session = Depends(get_database)):
    if not suspend_restaurant_by_id(db, restaurant_id):
        raise HTTPException(404, detail="Restaurant not found")

@router.get("/dishes", response_model=list[DishRead])
def get_dishes(db: Session = Depends(get_database)):
    return list_all_dishes(db)

@router.delete("/dishes/{dish_id}", status_code=204)
def delete_dish(dish_id: int, db: Session = Depends(get_database)):
    if not delete_dish_by_id(db, dish_id):
        raise HTTPException(404, detail="Dish not found")

@router.put("/dishes/{dish_id}/suspend")
def suspend_dish(dish_id: int, db: Session = Depends(get_database)):
    if not suspend_dish_by_id(db, dish_id):
        raise HTTPException(404, detail="Dish not found")

@router.get("/orders", response_model=list[OrderRead])
def get_orders(db: Session = Depends(get_database)):
    return list_all_orders(db)

@router.delete("/orders/{order_id}", status_code=204)
def delete_order(order_id: int, db: Session = Depends(get_database)):
    if not delete_order_by_id(db, order_id):
        raise HTTPException(404, detail="Order not found")

@router.get("/complaints", response_model=list[ComplaintRead])
def get_complaints(db: Session = Depends(get_database)):
    return list_all_complaints(db)

@router.put("/complaints/{complaint_id}/resolve")
def resolve_complaint(complaint_id: int, db: Session = Depends(get_database)):
    if not resolve_complaint_by_id(db, complaint_id):
        raise HTTPException(404, detail="Complaint not found")

@router.get("/stats/dashboard")
def get_dashboard_statistics(db: Session = Depends(get_database)):
    """Récupérer les statistiques pour le dashboard admin"""
    return get_dashboard_stats(db)

# === Routes pour les admins individuels (doit être APRÈS les routes spécifiques) ===

@router.get("/{email}", response_model=AdminRead)
def read_admin_by_email(email: str, db: Session = Depends(get_database)):
    admin = get_admin_by_email(db, email)
    if not admin:
        raise HTTPException(status_code=404, detail="Admin not found.")
    return admin
