"""
Router pour les promotions des restaurants
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import structure.models as models
import structure.schemas as schemas
from security.auth import get_current_restaurant_user
from main_services import get_database

router = APIRouter(prefix="/management/promotions", tags=["Restaurant Promotions"])

@router.get("/")
async def get_restaurant_promotions(
    current_user = Depends(get_current_restaurant_user),
    db = Depends(get_database)
):
    """Obtenir toutes les promotions du restaurant"""
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant non trouvé"
        )
    
    # Simuler des données de promotions (à remplacer par de vraies requêtes)
    promotions = []
    
    return promotions

@router.post("/")
async def create_restaurant_promotion(
    promotion_data: dict,
    current_user = Depends(get_current_restaurant_user),
    db = Depends(get_database)
):
    """Créer une nouvelle promotion"""
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant non trouvé"
        )
    
    # Simuler la création d'une promotion
    new_promotion = {
        "id": 1,
        "name": promotion_data.get("name", "Nouvelle promotion"),
        "description": promotion_data.get("description", ""),
        "discount_percentage": promotion_data.get("discount_percentage", 10),
        "start_date": promotion_data.get("start_date"),
        "end_date": promotion_data.get("end_date"),
        "is_active": True
    }
    
    return new_promotion

@router.put("/{promotion_id}")
async def update_restaurant_promotion(
    promotion_id: int,
    promotion_data: dict,
    current_user = Depends(get_current_restaurant_user),
    db = Depends(get_database)
):
    """Mettre à jour une promotion"""
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant non trouvé"
        )
    
    # Simuler la mise à jour d'une promotion
    updated_promotion = {
        "id": promotion_id,
        "name": promotion_data.get("name", "Promotion mise à jour"),
        "description": promotion_data.get("description", ""),
        "discount_percentage": promotion_data.get("discount_percentage", 10),
        "start_date": promotion_data.get("start_date"),
        "end_date": promotion_data.get("end_date"),
        "is_active": promotion_data.get("is_active", True)
    }
    
    return updated_promotion

@router.delete("/{promotion_id}")
async def delete_restaurant_promotion(
    promotion_id: int,
    current_user = Depends(get_current_restaurant_user),
    db = Depends(get_database)
):
    """Supprimer une promotion"""
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant non trouvé"
        )
    
    return {"message": f"Promotion {promotion_id} supprimée avec succès"}
