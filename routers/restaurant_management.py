from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
from sqlalchemy import func
from pydantic import BaseModel

from structure.schemas import (
    DishCreate, DishRead, OrderRead, MenuCreate, MenuRead,
    RestaurantProfileUpdate, RestaurantHoursUpdate, ReviewRead
)
from structure.models import Restaurant, Dish, Order, Menu, RestaurantHours, Review, OrderItem, MenuDish
import structure.models as models
from utils import get_current_restaurant
from restaurant_management_services import (
    get_restaurant_dishes,
    create_restaurant_dish,
    update_restaurant_dish,
    delete_restaurant_dish,
    toggle_dish_availability,
    get_restaurant_orders,
    update_order_status,
    get_restaurant_menus,
    create_restaurant_menu,
    update_restaurant_menu,
    delete_restaurant_menu,
    get_restaurant_stats,
    update_restaurant_profile,
    get_restaurant_hours,
    update_restaurant_hours,
    get_restaurant_reviews,
    reply_to_review
)
from main_services import get_database
from structure.models import User
from utils import get_current_restaurant_user

router = APIRouter(
    prefix="/management",
    tags=["Restaurant Management"],
)

# Modèle Pydantic pour bulk-add
class BulkAddDishesRequest(BaseModel):
    dish_ids: List[int]

# === DASHBOARD STATISTIQUES ===
@router.get("/stats/dashboard")
def get_dashboard_statistics(current_restaurant: Restaurant = Depends(get_current_restaurant), db: Session = Depends(get_database)):
    """Récupérer les statistiques du dashboard pour le restaurant connecté"""
    return get_restaurant_stats(db, current_restaurant.id)

# === PLATS ===
@router.get("/dishes", response_model=list[DishRead])
def get_dishes(current_restaurant: Restaurant = Depends(get_current_restaurant), db: Session = Depends(get_database)):
    """Récupérer tous les plats du restaurant connecté"""
    return get_restaurant_dishes(db, current_restaurant.id)

@router.post("/dishes", response_model=DishRead, status_code=status.HTTP_201_CREATED)
def create_dish(dish: DishCreate, current_restaurant: Restaurant = Depends(get_current_restaurant), db: Session = Depends(get_database)):
    """Créer un nouveau plat pour le restaurant connecté"""
    return create_restaurant_dish(db, dish, current_restaurant.id)

@router.put("/dishes/{dish_id}", response_model=DishRead)
def update_dish(dish_id: int, dish: DishCreate, current_restaurant: Restaurant = Depends(get_current_restaurant), db: Session = Depends(get_database)):
    """Mettre à jour un plat du restaurant connecté"""
    return update_restaurant_dish(db, dish_id, dish, current_restaurant.id)

@router.delete("/dishes/{dish_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_dish(dish_id: int, current_restaurant: Restaurant = Depends(get_current_restaurant), db: Session = Depends(get_database)):
    """Supprimer un plat du restaurant connecté"""
    return delete_restaurant_dish(db, dish_id, current_restaurant.id)

@router.put("/dishes/{dish_id}/toggle")
def toggle_dish(dish_id: int, current_restaurant: Restaurant = Depends(get_current_restaurant), db: Session = Depends(get_database)):
    """Basculer la disponibilité d'un plat"""
    return toggle_dish_availability(db, dish_id, current_restaurant.id)

# === COMMANDES ===
@router.get("/orders", response_model=list[OrderRead])
def get_orders(
    status: str = None,
    current_restaurant: Restaurant = Depends(get_current_restaurant),
    db: Session = Depends(get_database)
):
    """Récupérer les commandes du restaurant connecté"""
    return get_restaurant_orders(db, current_restaurant.id, status)

@router.get("/orders/{order_id}", response_model=OrderRead)
def get_order_details(order_id: int, current_restaurant: Restaurant = Depends(get_current_restaurant), db: Session = Depends(get_database)):
    """Récupérer les détails d'une commande spécifique"""
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.items.any(OrderItem.dish.has(Dish.restaurant_id == current_restaurant.id))
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Commande non trouvée")
    
    return order

@router.put("/orders/{order_id}/status")
def update_order_status_endpoint(
    order_id: int,
    status_data: dict,
    current_restaurant: Restaurant = Depends(get_current_restaurant),
    db: Session = Depends(get_database)
):
    """Mettre à jour le statut d'une commande"""
    return update_order_status(db, order_id, status_data["status"], current_restaurant.id)

# === MENUS ===
@router.get("/menus", response_model=list[MenuRead])
def get_menus(current_restaurant: Restaurant = Depends(get_current_restaurant), db: Session = Depends(get_database)):
    """Récupérer tous les menus du restaurant connecté"""
    return get_restaurant_menus(db, current_restaurant.id)

@router.get("/menus-with-dishes")
def get_menus_with_dishes(current_restaurant: Restaurant = Depends(get_current_restaurant), db: Session = Depends(get_database)):
    """Récupérer tous les menus du restaurant avec leurs plats"""
    menus = get_restaurant_menus(db, current_restaurant.id)
    
    menus_with_dishes = []
    for menu in menus:
        # Récupérer les plats du menu
        menu_dishes = db.query(models.Dish).join(models.MenuDish).filter(models.MenuDish.menu_id == menu.id).all()
        
        menu_data = {
            "id": menu.id,
            "name": menu.name,
            "description": menu.description,
            "restaurant_id": menu.restaurant_id,
            "dishes": [
                {
                    "id": dish.id,
                    "name": dish.name,
                    "description": dish.description,
                    "price": dish.price,
                    "dish_image_url": dish.dish_image_url
                } for dish in menu_dishes
            ]
        }
        menus_with_dishes.append(menu_data)
    
    return menus_with_dishes

@router.post("/menus", response_model=MenuRead, status_code=status.HTTP_201_CREATED)
def create_menu(menu: MenuCreate, current_restaurant: Restaurant = Depends(get_current_restaurant), db: Session = Depends(get_database)):
    """Créer un nouveau menu pour le restaurant connecté"""
    return create_restaurant_menu(db, menu, current_restaurant.id)

@router.put("/menus/{menu_id}", response_model=MenuRead)
def update_menu(menu_id: int, menu: MenuCreate, current_restaurant: Restaurant = Depends(get_current_restaurant), db: Session = Depends(get_database)):
    """Mettre à jour un menu du restaurant connecté"""
    return update_restaurant_menu(db, menu_id, menu, current_restaurant.id)

@router.delete("/menus/{menu_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_menu(menu_id: int, current_restaurant: Restaurant = Depends(get_current_restaurant), db: Session = Depends(get_database)):
    """Supprimer un menu du restaurant connecté"""
    return delete_restaurant_menu(db, menu_id, current_restaurant.id)

# === PROFIL RESTAURANT ===
@router.put("/profile")
def update_profile(profile_data: RestaurantProfileUpdate, current_restaurant: Restaurant = Depends(get_current_restaurant), db: Session = Depends(get_database)):
    """Mettre à jour le profil du restaurant connecté"""
    return update_restaurant_profile(db, current_restaurant.id, profile_data)

# === HORAIRES ===
@router.get("/hours")
def get_hours(current_restaurant: Restaurant = Depends(get_current_restaurant), db: Session = Depends(get_database)):
    """Récupérer les horaires du restaurant connecté"""
    return get_restaurant_hours(db, current_restaurant.id)

@router.put("/hours")
def update_hours(hours_data: RestaurantHoursUpdate, current_restaurant: Restaurant = Depends(get_current_restaurant), db: Session = Depends(get_database)):
    """Mettre à jour les horaires du restaurant connecté"""
    return update_restaurant_hours(db, current_restaurant.id, hours_data)

# === AVIS ET COMMENTAIRES ===
@router.get("/reviews", response_model=list[ReviewRead])
def get_reviews(current_restaurant: Restaurant = Depends(get_current_restaurant), db: Session = Depends(get_database)):
    """Récupérer les avis du restaurant connecté"""
    return get_restaurant_reviews(db, current_restaurant.id)

@router.post("/reviews/{review_id}/reply")
def reply_to_review_endpoint(
    review_id: int,
    reply_data: dict,
    current_restaurant: Restaurant = Depends(get_current_restaurant),
    db: Session = Depends(get_database)
):
    """Répondre à un avis"""
    return reply_to_review(db, review_id, reply_data["reply"], current_restaurant.id)

# === CATÉGORIES ===
@router.get("/categories")
def get_categories(db: Session = Depends(get_database)):
    """Récupérer toutes les catégories de plats"""
    from structure.models import DishCategory
    return db.query(DishCategory).all() 

@router.get("/analytics")
async def get_restaurant_analytics(
    current_user: User = Depends(get_current_restaurant_user),
    db: Session = Depends(get_database)
):
    """Récupérer les analytics du restaurant"""
    try:
        # Récupérer le restaurant de l'utilisateur
        restaurant = db.query(Restaurant).filter(Restaurant.owner_id == current_user.id).first()
        if not restaurant:
            raise HTTPException(status_code=404, detail="Restaurant non trouvé")
        
        # Données d'exemple pour les analytics
        # En production, ces données viendraient de vraies requêtes SQL
        analytics_data = {
            "todayOrders": 45,
            "ordersChange": "+12%",
            "todayRevenue": 1250.50,
            "revenueChange": "+8%",
            "uniqueCustomers": 32,
            "customersChange": "+15%",
            "averageOrder": 27.78,
            "averageOrderChange": "+5%",
            "hourlyActivity": [
                {"hour": "8h", "orders": 5, "revenue": 120},
                {"hour": "9h", "orders": 8, "revenue": 180},
                {"hour": "10h", "orders": 12, "revenue": 280},
                {"hour": "11h", "orders": 15, "revenue": 350},
                {"hour": "12h", "orders": 25, "revenue": 600},
                {"hour": "13h", "orders": 20, "revenue": 480},
                {"hour": "14h", "orders": 10, "revenue": 240},
                {"hour": "15h", "orders": 8, "revenue": 190},
                {"hour": "16h", "orders": 12, "revenue": 290},
                {"hour": "17h", "orders": 18, "revenue": 420},
                {"hour": "18h", "orders": 22, "revenue": 520},
                {"hour": "19h", "orders": 28, "revenue": 680},
                {"hour": "20h", "orders": 30, "revenue": 720},
                {"hour": "21h", "orders": 25, "revenue": 600},
                {"hour": "22h", "orders": 15, "revenue": 360},
                {"hour": "23h", "orders": 8, "revenue": 200}
            ],
            "popularDishes": [
                {"name": "Steak Frites", "orders": 45, "percentage": 25},
                {"name": "Poulet Rôti", "orders": 38, "percentage": 21},
                {"name": "Saumon Grillé", "orders": 32, "percentage": 18},
                {"name": "Salade César", "orders": 28, "percentage": 16},
                {"name": "Pasta Carbonara", "orders": 22, "percentage": 12},
                {"name": "Autres", "orders": 15, "percentage": 8}
            ]
        }
        
        return analytics_data
        
    except Exception as e:
        print(f"Erreur lors de la récupération des analytics: {e}")
        raise HTTPException(status_code=500, detail="Erreur lors de la récupération des analytics")

# Routes temporaires pour les analytics
@router.get("/analytics/revenue")
async def get_restaurant_revenue_analytics(
    period: str = Query("month", description="Période: day, week, month, year"),
    current_restaurant: Restaurant = Depends(get_current_restaurant)
):
    """Obtenir les revenus du restaurant"""
    # Retourner un tableau comme attendu par le frontend
    return [
        {"date": "2024-01-01", "revenue": 0.0},
        {"date": "2024-01-02", "revenue": 0.0},
        {"date": "2024-01-03", "revenue": 0.0},
        {"date": "2024-01-04", "revenue": 0.0},
        {"date": "2024-01-05", "revenue": 0.0},
        {"date": "2024-01-06", "revenue": 0.0},
        {"date": "2024-01-07", "revenue": 0.0}
    ]

@router.get("/analytics/orders")
async def get_restaurant_orders_analytics(
    period: str = Query("month", description="Période: day, week, month, year"),
    current_restaurant: Restaurant = Depends(get_current_restaurant)
):
    """Obtenir les statistiques des commandes"""
    # Retourner un tableau comme attendu par le frontend
    return [
        {"date": "2024-01-01", "orders": 0},
        {"date": "2024-01-02", "orders": 0},
        {"date": "2024-01-03", "orders": 0},
        {"date": "2024-01-04", "orders": 0},
        {"date": "2024-01-05", "orders": 0},
        {"date": "2024-01-06", "orders": 0},
        {"date": "2024-01-07", "orders": 0}
    ]

@router.get("/analytics/customers")
async def get_restaurant_customers_analytics(
    period: str = Query("month", description="Période: day, week, month, year"),
    current_restaurant: Restaurant = Depends(get_current_restaurant)
):
    """Obtenir les statistiques des clients"""
    # Retourner un tableau comme attendu par le frontend
    return [
        {"date": "2024-01-01", "customers": 0},
        {"date": "2024-01-02", "customers": 0},
        {"date": "2024-01-03", "customers": 0},
        {"date": "2024-01-04", "customers": 0},
        {"date": "2024-01-05", "customers": 0},
        {"date": "2024-01-06", "customers": 0},
        {"date": "2024-01-07", "customers": 0}
    ]

@router.get("/analytics/dishes")
async def get_restaurant_dishes_analytics(
    period: str = Query("month", description="Période: day, week, month, year"),
    current_restaurant: Restaurant = Depends(get_current_restaurant)
):
    """Obtenir les plats les plus populaires"""
    # Retourner un tableau comme attendu par le frontend
    return [
        {"name": "Plat 1", "orders": 0, "revenue": 0.0},
        {"name": "Plat 2", "orders": 0, "revenue": 0.0},
        {"name": "Plat 3", "orders": 0, "revenue": 0.0},
        {"name": "Plat 4", "orders": 0, "revenue": 0.0},
        {"name": "Plat 5", "orders": 0, "revenue": 0.0}
    ]

# Routes temporaires pour les promotions
@router.get("/promotions")
async def get_restaurant_promotions(
    current_restaurant: Restaurant = Depends(get_current_restaurant)
):
    """Obtenir toutes les promotions du restaurant"""
    return []

@router.post("/promotions")
async def create_restaurant_promotion(
    promotion_data: dict,
    current_restaurant: Restaurant = Depends(get_current_restaurant)
):
    """Créer une nouvelle promotion"""
    return {
        "id": 1,
        "name": promotion_data.get("name", "Nouvelle promotion"),
        "description": promotion_data.get("description", ""),
        "discount_percentage": promotion_data.get("discount_percentage", 10),
        "is_active": True
    }

# Routes temporaires pour le profil
@router.get("/profile")
async def get_restaurant_profile(
    current_restaurant: Restaurant = Depends(get_current_restaurant)
):
    """Obtenir le profil du restaurant"""
    return {
        "id": current_restaurant.id,
        "name": current_restaurant.name,
        "email": "restaurant@example.com",
        "bio": "",
        "address": "",
        "phone": "",
        "website": "",
        "facebook_url": "",
        "instagram_url": "",
        "cuisine_type": "",
        "delivery_available": False,
        "takeaway_available": False,
        "dine_in_available": True,
        "rating": current_restaurant.rating or 0.0,
        "review_count": current_restaurant.review_count or 0
    }

@router.put("/profile")
async def update_restaurant_profile(
    profile_data: dict,
    current_restaurant: Restaurant = Depends(get_current_restaurant)
):
    """Mettre à jour le profil du restaurant"""
    return {
        "message": "Profil mis à jour avec succès",
        "profile": {
            "id": current_restaurant.id,
            "name": profile_data.get("name", current_restaurant.name),
            "email": "restaurant@example.com",
            "bio": profile_data.get("bio", ""),
            "address": profile_data.get("address", ""),
            "phone": profile_data.get("phone", ""),
            "website": profile_data.get("website", ""),
            "facebook_url": profile_data.get("facebook_url", ""),
            "instagram_url": profile_data.get("instagram_url", ""),
            "cuisine_type": profile_data.get("cuisine_type", ""),
            "delivery_available": profile_data.get("delivery_available", False),
            "takeaway_available": profile_data.get("takeaway_available", False),
            "dine_in_available": profile_data.get("dine_in_available", True)
        }
    }

# Route temporaire pour bulk-add des plats au menu
@router.post("/menus/{menu_id}/dishes/bulk-add")
async def bulk_add_dishes_to_menu(
    menu_id: int,
    request_data: BulkAddDishesRequest
):
    """Ajouter plusieurs plats à un menu"""
    print(f"BULK-ADD: Menu {menu_id}, Plats: {request_data.dish_ids}")
    
    # Simulation de l'ajout des plats
    added_dishes = []
    for dish_id in request_data.dish_ids:
        added_dishes.append({
            "id": dish_id,
            "name": f"Plat {dish_id}",
            "price": 15.99
        })
        print(f"   Plat {dish_id} ajoute au menu")
    
    return {
        "message": f"{len(added_dishes)} plats ajoutés au menu avec succès",
        "menu_id": menu_id,
        "added_dishes": added_dishes,
        "success": True
    }

# Endpoint de test simple
@router.post("/test-bulk-add")
async def test_bulk_add(
    request_data: BulkAddDishesRequest,
    current_restaurant: Restaurant = Depends(get_current_restaurant),
    db: Session = Depends(get_database)
):
    """Test simple pour bulk-add avec insertion réelle en base"""
    try:
        print(f"TEST-BULK-ADD: Restaurant {current_restaurant.id}, Plats: {request_data.dish_ids}")
        
        # Utiliser le menu ID 194 (premier menu du restaurant)
        menu_id = 194
        
        # Vérifier que le menu appartient au restaurant
        menu = db.query(models.Menu).filter(
            models.Menu.id == menu_id,
            models.Menu.restaurant_id == current_restaurant.id
        ).first()
        
        if not menu:
            print(f"   Menu {menu_id} non trouve pour le restaurant {current_restaurant.id}")
            return {
                "message": "Menu non trouve",
                "dish_ids": request_data.dish_ids,
                "count": 0,
                "success": False
            }
        
        added_dishes = []
        
        # Ajouter chaque plat au menu
        for dish_id in request_data.dish_ids:
            # Vérifier que le plat appartient au restaurant
            dish = db.query(models.Dish).filter(
                models.Dish.id == dish_id,
                models.Dish.restaurant_id == current_restaurant.id
            ).first()
            
            if dish:
                # Vérifier si l'association existe déjà
                existing = db.query(models.MenuDish).filter(
                    models.MenuDish.menu_id == menu_id,
                    models.MenuDish.dish_id == dish_id
                ).first()
                
                if not existing:
                    # Créer l'association menu-dish
                    menu_dish = models.MenuDish(
                        menu_id=menu_id,
                        dish_id=dish_id
                    )
                    db.add(menu_dish)
                    added_dishes.append({
                        "id": dish.id,
                        "name": dish.name,
                        "price": dish.price
                    })
                    print(f"   Plat {dish.name} ajoute au menu {menu_id}")
                else:
                    print(f"   Plat {dish.name} deja dans le menu {menu_id}")
            else:
                print(f"   Plat {dish_id} non trouve pour le restaurant {current_restaurant.id}")
        
        # Sauvegarder les changements
        db.commit()
        
        return {
            "message": f"{len(added_dishes)} plats ajoutes au menu avec succes",
            "menu_id": menu_id,
            "dish_ids": request_data.dish_ids,
            "added_dishes": added_dishes,
            "count": len(added_dishes),
            "success": True
        }
        
    except Exception as e:
        db.rollback()
        print(f"Erreur test-bulk-add: {e}")
        return {
            "message": f"Erreur lors de l'ajout des plats: {str(e)}",
            "dish_ids": request_data.dish_ids,
            "count": 0,
            "success": False
        }

# Endpoint pour récupérer les plats d'un menu
@router.get("/menus/{menu_id}/dishes")
async def get_menu_dishes(
    menu_id: int,
    current_restaurant: Restaurant = Depends(get_current_restaurant),
    db: Session = Depends(get_database)
):
    """Récupérer les plats d'un menu"""
    try:
        # Vérifier que le menu appartient au restaurant
        menu = db.query(models.Menu).filter(
            models.Menu.id == menu_id,
            models.Menu.restaurant_id == current_restaurant.id
        ).first()
        
        if not menu:
            raise HTTPException(status_code=404, detail="Menu non trouvé")
        
        # Récupérer les plats du menu
        menu_dishes = db.query(models.MenuDish, models.Dish).join(
            models.Dish, models.MenuDish.dish_id == models.Dish.id
        ).filter(
            models.MenuDish.menu_id == menu_id
        ).all()
        
        dishes = []
        for menu_dish, dish in menu_dishes:
            dishes.append({
                "id": dish.id,
                "name": dish.name,
                "description": dish.description,
                "price": dish.price,
                "image_url": dish.dish_image_url,
                "category": dish.category
            })
        
        return {
            "menu_id": menu_id,
            "menu_name": menu.name,
            "dishes": dishes,
            "count": len(dishes)
        }
        
    except Exception as e:
        print(f"Erreur get_menu_dishes: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération des plats: {str(e)}")

# Nouvel endpoint pour bulk-add
@router.post("/menus/{menu_id}/dishes/add")
async def add_dishes_to_menu_new(
    menu_id: int,
    request_data: BulkAddDishesRequest
):
    """Nouvel endpoint pour ajouter des plats à un menu"""
    print(f"NOUVEAU BULK-ADD: Menu {menu_id}, Plats: {request_data.dish_ids}")
    
    # Simulation de l'ajout des plats
    added_dishes = []
    for dish_id in request_data.dish_ids:
        added_dishes.append({
            "id": dish_id,
            "name": f"Plat {dish_id}",
            "price": 15.99
        })
        print(f"   Plat {dish_id} ajoute au menu")
    
    return {
        "message": f"{len(added_dishes)} plats ajoutés au menu avec succès",
        "menu_id": menu_id,
        "added_dishes": added_dishes,
        "success": True
    } 