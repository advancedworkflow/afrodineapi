"""
Router pour l'API de management des restaurants
Fournit tous les endpoints nécessaires pour les pages de management
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional
from datetime import datetime

import main_services as services
from services.management_service import ManagementService
from structure.schemas import RestaurantSettingsUpdate

router = APIRouter(prefix="/api/restaurant-management", tags=["Restaurant Management"])

# ==================== DASHBOARD ====================

@router.get("/dashboard/{restaurant_id}")
async def get_dashboard_stats(
    restaurant_id: int,
    db: Session = Depends(services.get_database)
):
    """Récupère les statistiques du dashboard"""
    try:
        management_service = ManagementService(db)
        stats = management_service.get_dashboard_stats(restaurant_id)
        return {"success": True, "data": stats}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# ==================== COMMANDES ====================

@router.get("/orders/{restaurant_id}")
async def get_restaurant_orders(
    restaurant_id: int,
    status: Optional[str] = Query(None, description="Filtrer par statut"),
    limit: int = Query(50, description="Nombre maximum de commandes"),
    db: Session = Depends(services.get_database)
):
    """Récupère les commandes d'un restaurant"""
    try:
        management_service = ManagementService(db)
        orders = management_service.get_orders(restaurant_id, status, limit)
        return {"success": True, "data": orders}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.put("/orders/{order_id}/status")
async def update_order_status(
    order_id: int,
    status_update: Dict[str, str],
    db: Session = Depends(services.get_database)
):
    """Met à jour le statut d'une commande"""
    try:
        management_service = ManagementService(db)
        success = management_service.update_order_status(order_id, status_update['status'])
        
        if success:
            return {"success": True, "message": "Statut mis à jour avec succès"}
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Commande non trouvée"
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# ==================== PLATS ====================

@router.get("/dishes/{restaurant_id}")
async def get_restaurant_dishes(
    restaurant_id: int,
    category_id: Optional[int] = Query(None, description="Filtrer par catégorie"),
    db: Session = Depends(services.get_database)
):
    """Récupère les plats d'un restaurant"""
    try:
        management_service = ManagementService(db)
        dishes = management_service.get_dishes(restaurant_id, category_id)
        return {"success": True, "data": dishes}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/dishes/{restaurant_id}")
async def create_dish(
    restaurant_id: int,
    dish_data: Dict[str, Any],
    db: Session = Depends(services.get_database)
):
    """Crée un nouveau plat"""
    try:
        management_service = ManagementService(db)
        result = management_service.create_dish(restaurant_id, dish_data)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.put("/dishes/{dish_id}")
async def update_dish(
    dish_id: int,
    dish_data: Dict[str, Any],
    db: Session = Depends(services.get_database)
):
    """Met à jour un plat"""
    try:
        management_service = ManagementService(db)
        success = management_service.update_dish(dish_id, dish_data)
        
        if success:
            return {"success": True, "message": "Plat mis à jour avec succès"}
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Plat non trouvé"
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.delete("/dishes/{dish_id}")
async def delete_dish(
    dish_id: int,
    db: Session = Depends(services.get_database)
):
    """Supprime un plat"""
    try:
        management_service = ManagementService(db)
        success = management_service.delete_dish(dish_id)
        
        if success:
            return {"success": True, "message": "Plat supprimé avec succès"}
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Plat non trouvé"
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# ==================== EMPLOYÉS ====================

@router.get("/employees/{restaurant_id}")
async def get_restaurant_employees(
    restaurant_id: int,
    db: Session = Depends(services.get_database)
):
    """Récupère les employés d'un restaurant"""
    try:
        management_service = ManagementService(db)
        employees = management_service.get_employees(restaurant_id)
        return {"success": True, "data": employees}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/employees/{restaurant_id}")
async def create_employee(
    restaurant_id: int,
    employee_data: Dict[str, Any],
    db: Session = Depends(services.get_database)
):
    """Crée un nouvel employé"""
    try:
        management_service = ManagementService(db)
        result = management_service.create_employee(restaurant_id, employee_data)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# ==================== WALLET ====================

@router.get("/wallet/{restaurant_id}")
async def get_wallet_info(
    restaurant_id: int,
    db: Session = Depends(services.get_database)
):
    """Récupère les informations du wallet"""
    try:
        management_service = ManagementService(db)
        wallet_info = management_service.get_wallet_info(restaurant_id)
        return {"success": True, "data": wallet_info}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# ==================== ANALYTICS ====================

@router.get("/analytics/{restaurant_id}")
async def get_revenue_analytics(
    restaurant_id: int,
    days: int = Query(30, description="Nombre de jours pour l'analyse"),
    db: Session = Depends(services.get_database)
):
    """Récupère les analytics de revenus"""
    try:
        management_service = ManagementService(db)
        analytics = management_service.get_revenue_analytics(restaurant_id, days)
        return {"success": True, "data": analytics}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# ==================== SETTINGS ====================

@router.get("/settings/{restaurant_id}")
async def get_restaurant_settings(
    restaurant_id: int,
    db: Session = Depends(services.get_database)
):
    """Récupère les paramètres du restaurant"""
    try:
        management_service = ManagementService(db)
        settings = management_service.get_restaurant_settings(restaurant_id)
        return {"success": True, "data": settings}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.put("/settings/{restaurant_id}")
async def update_restaurant_settings(
    restaurant_id: int,
    settings_data: Dict[str, Any],
    db: Session = Depends(services.get_database)
):
    """Met à jour les paramètres du restaurant"""
    try:
        management_service = ManagementService(db)
        success = management_service.update_restaurant_settings(restaurant_id, settings_data)
        
        if success:
            return {"success": True, "message": "Paramètres mis à jour avec succès"}
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Restaurant non trouvé"
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# ==================== UTILITAIRES ====================

@router.get("/health")
async def health_check():
    """Vérification de la santé de l'API"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "Restaurant Management API"
    }












