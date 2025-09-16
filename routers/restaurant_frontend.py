"""
Router pour les endpoints frontend restaurant
Endpoints simplifiés pour le frontend React
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import main_services as services
from structure.models import Order, OrderItem, User, Restaurant, Dish, Wallet, WalletTransaction, Commission
from sqlalchemy import func, desc, and_, or_

router = APIRouter(prefix="/restaurant", tags=["Restaurant Frontend"])

# ==================== AUTHENTICATION ====================

@router.get("/me")
async def get_restaurant_info(
    db: Session = Depends(services.get_database)
):
    """Récupère les informations du restaurant connecté"""
    try:
        # Pour l'instant, on utilise l'ID 1 par défaut
        # TODO: Récupérer l'ID du restaurant depuis le token JWT
        restaurant_id = 1
        
        restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
        if not restaurant:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Restaurant non trouvé"
            )
        
        return {
            "id": restaurant.id,
            "name": restaurant.name or "Restaurant",
            "email": restaurant.email or "",
            "phone": restaurant.phone or "",
            "address": restaurant.address or "",
            "description": restaurant.description or "",
            "image_url": restaurant.image_url or "",
            "banner_url": restaurant.banner_url or "",
            "is_active": restaurant.is_active or True
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des informations: {str(e)}"
        )

# ==================== DASHBOARD ====================

@router.get("/dashboard/stats/")
async def get_dashboard_stats(
    db: Session = Depends(services.get_database)
):
    """Récupère les statistiques du dashboard pour le restaurant connecté"""
    try:
        # Pour l'instant, on utilise l'ID 1 par défaut
        # TODO: Récupérer l'ID du restaurant depuis le token JWT
        restaurant_id = 1
        
        # Compter les commandes par statut (via OrderItem -> Dish)
        pending_orders = db.query(Order).join(OrderItem).join(Dish).filter(
            and_(Dish.restaurant_id == restaurant_id, Order.status == "pending")
        ).distinct().count()
        
        preparing_orders = db.query(Order).join(OrderItem).join(Dish).filter(
            and_(Dish.restaurant_id == restaurant_id, Order.status == "preparing")
        ).distinct().count()
        
        ready_orders = db.query(Order).join(OrderItem).join(Dish).filter(
            and_(Dish.restaurant_id == restaurant_id, Order.status == "ready")
        ).distinct().count()
        
        delivered_orders = db.query(Order).join(OrderItem).join(Dish).filter(
            and_(Dish.restaurant_id == restaurant_id, Order.status == "delivered")
        ).distinct().count()
        
        # Calculer le revenu total (via OrderItem -> Dish)
        total_revenue = db.query(func.sum(OrderItem.total_price)).join(Order).join(Dish).filter(
            and_(Dish.restaurant_id == restaurant_id, Order.paid == True)
        ).scalar() or 0
        
        # Revenu d'aujourd'hui
        today = datetime.now().date()
        today_revenue = db.query(func.sum(OrderItem.total_price)).join(Order).join(Dish).filter(
            and_(
                Dish.restaurant_id == restaurant_id,
                Order.paid == True,
                func.date(Order.created) == today
            )
        ).scalar() or 0
        
        # Nombre total de commandes
        total_orders = db.query(Order).join(OrderItem).join(Dish).filter(
            Dish.restaurant_id == restaurant_id
        ).distinct().count()
        
        # Valeur moyenne des commandes
        avg_order_value = db.query(func.avg(OrderItem.total_price)).join(Order).join(Dish).filter(
            and_(Dish.restaurant_id == restaurant_id, Order.paid == True)
        ).scalar() or 0
        
        return {
            "pendingOrders": pending_orders,
            "preparingOrders": preparing_orders,
            "readyOrders": ready_orders,
            "deliveredOrders": delivered_orders,
            "totalRevenue": float(total_revenue),
            "todayRevenue": float(today_revenue),
            "totalOrders": total_orders,
            "averageOrderValue": float(avg_order_value)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des statistiques: {str(e)}"
        )

# ==================== COMMANDES ====================

@router.get("/orders/")
async def get_restaurant_orders(
    page: int = Query(1, description="Numéro de page"),
    limit: int = Query(20, description="Nombre de commandes par page"),
    status: Optional[str] = Query(None, description="Filtrer par statut"),
    search: Optional[str] = Query(None, description="Rechercher dans les commandes"),
    db: Session = Depends(services.get_database)
):
    """Récupère les commandes du restaurant connecté"""
    try:
        # Pour l'instant, on utilise l'ID 1 par défaut
        # TODO: Récupérer l'ID du restaurant depuis le token JWT
        restaurant_id = 1
        
        # Construire la requête de base (via OrderItem -> Dish)
        query = db.query(Order).join(OrderItem).join(Dish).filter(Dish.restaurant_id == restaurant_id).distinct()
        
        # Appliquer les filtres
        if status and status != "all":
            query = query.filter(Order.status == status)
        
        if search:
            query = query.filter(
                or_(
                    Order.customer_name.ilike(f"%{search}%"),
                    Order.order_number.ilike(f"%{search}%")
                )
            )
        
        # Compter le total
        total = query.count()
        
        # Appliquer la pagination
        offset = (page - 1) * limit
        orders = query.order_by(desc(Order.created)).offset(offset).limit(limit).all()
        
        # Formater les commandes
        formatted_orders = []
        for order in orders:
            # Récupérer les items de la commande
            order_items = db.query(OrderItem).filter(OrderItem.order_id == order.id).all()
            
            formatted_order = {
                "id": order.id,
                "order_number": order.order_number or f"#{order.id}",
                "customer_name": order.customer_name or "Client inconnu",
                "customer_phone": order.phone or "",
                "customer_email": order.email or "",
                "total": float(order.total) if order.total else 0,
                "status": order.status or "pending",
                "created_at": order.created.isoformat() if order.created else datetime.now().isoformat(),
                "delivery_address": order.address or "",
                "items": [
                    {
                        "dish_name": item.dish_name or "Plat inconnu",
                        "quantity": item.quantity or 1,
                        "price": float(item.price) if item.price else 0
                    }
                    for item in order_items
                ],
                "items_count": len(order_items)
            }
            formatted_orders.append(formatted_order)
        
        return {
            "results": formatted_orders,
            "count": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des commandes: {str(e)}"
        )

@router.patch("/orders/{order_id}/status/")
async def update_order_status(
    order_id: int,
    status_data: dict,
    db: Session = Depends(services.get_database)
):
    """Met à jour le statut d'une commande"""
    try:
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Commande non trouvée"
            )
        
        new_status = status_data.get("status")
        if not new_status:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Statut requis"
            )
        
        order.status = new_status
        order.updated = datetime.now()
        db.commit()
        
        return {"success": True, "message": "Statut mis à jour avec succès"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la mise à jour du statut: {str(e)}"
        )

# ==================== PLATS ====================

@router.get("/dishes/")
async def get_restaurant_dishes(
    page: int = Query(1, description="Numéro de page"),
    limit: int = Query(20, description="Nombre de plats par page"),
    category: Optional[str] = Query(None, description="Filtrer par catégorie"),
    status: Optional[str] = Query(None, description="Filtrer par statut"),
    search: Optional[str] = Query(None, description="Rechercher dans les plats"),
    db: Session = Depends(services.get_database)
):
    """Récupère les plats du restaurant connecté"""
    try:
        # Pour l'instant, on utilise l'ID 1 par défaut
        # TODO: Récupérer l'ID du restaurant depuis le token JWT
        restaurant_id = 1
        
        # Construire la requête de base
        query = db.query(Dish).filter(Dish.restaurant_id == restaurant_id)
        
        # Appliquer les filtres
        if category:
            query = query.filter(Dish.category_id == category)
        
        if status:
            query = query.filter(Dish.status == status)
        
        if search:
            query = query.filter(Dish.name.ilike(f"%{search}%"))
        
        # Compter le total
        total = query.count()
        
        # Appliquer la pagination
        offset = (page - 1) * limit
        dishes = query.order_by(desc(Dish.created_at)).offset(offset).limit(limit).all()
        
        # Formater les plats
        formatted_dishes = []
        for dish in dishes:
            formatted_dish = {
                "id": dish.id,
                "name": dish.name or "Plat sans nom",
                "description": dish.description or "",
                "price": float(dish.price) if dish.price else 0,
                "category": {
                    "id": dish.category_id or 1,
                    "name": "Catégorie par défaut"
                },
                "status": dish.status or "active",
                "preparation_time": dish.preparation_time or 15,
                "image_url": dish.image_url or "",
                "rating": 4.5,  # TODO: Calculer la note moyenne
                "reviews_count": 0  # TODO: Compter les avis
            }
            formatted_dishes.append(formatted_dish)
        
        return {
            "results": formatted_dishes,
            "count": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des plats: {str(e)}"
        )

# ==================== ANALYTICS ====================

@router.get("/analytics/")
async def get_restaurant_analytics(
    period: str = Query("week", description="Période d'analyse"),
    db: Session = Depends(services.get_database)
):
    """Récupère les analytics du restaurant"""
    try:
        # Pour l'instant, on utilise l'ID 1 par défaut
        # TODO: Récupérer l'ID du restaurant depuis le token JWT
        restaurant_id = 1
        
        # Calculer la période
        now = datetime.now()
        if period == "week":
            start_date = now - timedelta(days=7)
        elif period == "month":
            start_date = now - timedelta(days=30)
        elif period == "quarter":
            start_date = now - timedelta(days=90)
        else:
            start_date = now - timedelta(days=7)
        
        # Revenus
        total_revenue = db.query(func.sum(OrderItem.total_price)).join(Order).join(Dish).filter(
            and_(Dish.restaurant_id == restaurant_id, Order.paid == True)
        ).scalar() or 0
        
        period_revenue = db.query(func.sum(OrderItem.total_price)).join(Order).join(Dish).filter(
            and_(
                Dish.restaurant_id == restaurant_id,
                Order.paid == True,
                Order.created >= start_date
            )
        ).scalar() or 0
        
        # Commandes
        total_orders = db.query(Order).join(OrderItem).join(Dish).filter(
            Dish.restaurant_id == restaurant_id
        ).distinct().count()
        period_orders = db.query(Order).join(OrderItem).join(Dish).filter(
            and_(Dish.restaurant_id == restaurant_id, Order.created >= start_date)
        ).distinct().count()
        
        # Clients uniques
        unique_customers = db.query(func.count(func.distinct(Order.customer_id))).join(OrderItem).join(Dish).filter(
            Dish.restaurant_id == restaurant_id
        ).scalar() or 0
        
        # Valeur moyenne des commandes
        avg_order_value = db.query(func.avg(OrderItem.total_price)).join(Order).join(Dish).filter(
            and_(Dish.restaurant_id == restaurant_id, Order.paid == True)
        ).scalar() or 0
        
        return {
            "revenue": {
                "total": float(total_revenue),
                "period": float(period_revenue),
                "change": 12.5  # TODO: Calculer le changement
            },
            "orders": {
                "total": total_orders,
                "period": period_orders,
                "change": 8.3  # TODO: Calculer le changement
            },
            "customers": {
                "total": unique_customers,
                "new": 5,  # TODO: Calculer les nouveaux clients
                "returning": unique_customers - 5
            },
            "averageOrderValue": float(avg_order_value)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des analytics: {str(e)}"
        )

# ==================== PORTEFEUILLE ====================

@router.get("/wallet/")
async def get_restaurant_wallet(
    db: Session = Depends(services.get_database)
):
    """Récupère les informations du portefeuille du restaurant"""
    try:
        # Pour l'instant, on utilise l'ID 1 par défaut
        # TODO: Récupérer l'ID du restaurant depuis le token JWT
        restaurant_id = 1
        
        # Récupérer le portefeuille
        wallet = db.query(Wallet).filter(Wallet.restaurant_id == restaurant_id).first()
        
        if not wallet:
            # Créer un portefeuille par défaut
            wallet = Wallet(
                restaurant_id=restaurant_id,
                balance=0.0
            )
            db.add(wallet)
            db.commit()
            db.refresh(wallet)
        
        # Calculer les statistiques
        total_earnings = db.query(func.sum(WalletTransaction.amount)).filter(
            and_(
                WalletTransaction.wallet_id == wallet.id,
                WalletTransaction.type == "credit"
            )
        ).scalar() or 0
        
        pending_amount = db.query(func.sum(WalletTransaction.amount)).filter(
            and_(
                WalletTransaction.wallet_id == wallet.id,
                WalletTransaction.type == "credit"
            )
        ).scalar() or 0
        
        # Revenus de ce mois
        this_month = datetime.now().replace(day=1)
        this_month_earnings = db.query(func.sum(WalletTransaction.amount)).filter(
            and_(
                WalletTransaction.wallet_id == wallet.id,
                WalletTransaction.type == "credit",
                WalletTransaction.created_at >= this_month
            )
        ).scalar() or 0
        
        return {
            "balance": float(wallet.balance),
            "pending": float(pending_amount),
            "totalEarnings": float(total_earnings),
            "thisMonth": float(this_month_earnings),
            "currency": "EUR"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération du portefeuille: {str(e)}"
        )

@router.get("/transactions/")
async def get_restaurant_transactions(
    page: int = Query(1, description="Numéro de page"),
    limit: int = Query(20, description="Nombre de transactions par page"),
    db: Session = Depends(services.get_database)
):
    """Récupère les transactions du restaurant"""
    try:
        # Pour l'instant, on utilise l'ID 1 par défaut
        # TODO: Récupérer l'ID du restaurant depuis le token JWT
        restaurant_id = 1
        
        # Récupérer le portefeuille
        wallet = db.query(Wallet).filter(Wallet.restaurant_id == restaurant_id).first()
        if not wallet:
            return {"results": [], "count": 0, "page": page, "limit": limit, "total_pages": 0}
        
        # Récupérer les transactions
        query = db.query(WalletTransaction).filter(WalletTransaction.wallet_id == wallet.id)
        total = query.count()
        
        offset = (page - 1) * limit
        transactions = query.order_by(desc(WalletTransaction.created_at)).offset(offset).limit(limit).all()
        
        # Formater les transactions
        formatted_transactions = []
        for transaction in transactions:
            formatted_transaction = {
                "id": transaction.id,
                "type": transaction.type,
                "amount": float(transaction.amount),
                "description": transaction.description or "",
                "status": "completed",  # WalletTransaction n'a pas de champ status
                "created_at": transaction.created_at.isoformat() if transaction.created_at else datetime.now().isoformat()
            }
            formatted_transactions.append(formatted_transaction)
        
        return {
            "results": formatted_transactions,
            "count": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des transactions: {str(e)}"
        )

# ==================== RESTAURANTS SIMILAIRES ====================

@router.get("/similar/")
async def get_similar_restaurants(
    limit: int = Query(5, description="Nombre de restaurants similaires"),
    db: Session = Depends(services.get_database)
):
    """Récupère les restaurants similaires"""
    try:
        # Pour l'instant, on utilise l'ID 1 par défaut
        # TODO: Récupérer l'ID du restaurant depuis le token JWT
        restaurant_id = 1
        
        # Récupérer le restaurant actuel
        current_restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
        if not current_restaurant:
            return {"results": []}
        
        # Récupérer d'autres restaurants (exclure le restaurant actuel)
        similar_restaurants = db.query(Restaurant).filter(
            and_(
                Restaurant.id != restaurant_id,
                Restaurant.is_active == True
            )
        ).limit(limit).all()
        
        # Formater les restaurants similaires
        formatted_restaurants = []
        for restaurant in similar_restaurants:
            formatted_restaurant = {
                "id": restaurant.id,
                "name": restaurant.name or "Restaurant",
                "description": restaurant.description or "",
                "image_url": restaurant.image_url or "",
                "rating": 4.5,  # TODO: Calculer la note moyenne
                "delivery_time": "25-35 min",  # TODO: Calculer le temps de livraison
                "cuisine_type": "Africaine"  # TODO: Récupérer le type de cuisine
            }
            formatted_restaurants.append(formatted_restaurant)
        
        return {"results": formatted_restaurants}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des restaurants similaires: {str(e)}"
        )
