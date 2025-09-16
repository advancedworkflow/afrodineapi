
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from main_services import get_database as get_db
from models.promotion_simple import Promotion, PromotionType, PromotionStatus
from schemas.promotion_simple import (
    PromotionCreate, 
    PromotionUpdate, 
    PromotionResponse, 
    PromotionListResponse,
    PromotionFilter,
    PromotionStats
)
from security.auth import get_current_restaurant_user
from crud import promotion as promotion_crud

router = APIRouter(prefix="/promotions", tags=["promotions"])

@router.get("/", response_model=PromotionListResponse)
async def get_promotions(
    page: int = Query(1, ge=1, description="Numéro de page"),
    size: int = Query(20, ge=1, le=100, description="Taille de la page"),
    restaurant_id: Optional[int] = Query(None, description="Filtrer par restaurant"),
    dish_id: Optional[int] = Query(None, description="Filtrer par plat"),
    promotion_type: Optional[PromotionType] = Query(None, description="Filtrer par type"),
    status: Optional[PromotionStatus] = Query(None, description="Filtrer par statut"),
    is_featured: Optional[bool] = Query(None, description="Filtrer par mise en avant"),
    is_active: Optional[bool] = Query(None, description="Filtrer par statut actif"),
    is_valid: Optional[bool] = Query(None, description="Filtrer par validité"),
    search: Optional[str] = Query(None, description="Recherche textuelle"),
    db: Session = Depends(get_db)
):
    """Récupère la liste des promotions avec filtres"""
    try:
        filter_params = PromotionFilter(
            restaurant_id=restaurant_id,
            dish_id=dish_id,
            promotion_type=promotion_type,
            status=status,
            is_featured=is_featured,
            is_active=is_active,
            is_valid=is_valid,
            search=search
        )
        
        promotions, total = promotion_crud.get_promotions(
            db=db, 
            skip=(page - 1) * size, 
            limit=size, 
            filters=filter_params
        )
        
        return PromotionListResponse(
            promotions=promotions,
            total=total,
            page=page,
            size=size,
            pages=(total + size - 1) // size
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des promotions: {str(e)}"
        )

@router.get("/{promotion_id}", response_model=PromotionResponse)
async def get_promotion(
    promotion_id: int,
    db: Session = Depends(get_db)
):
    """Récupère une promotion par son ID"""
    promotion = promotion_crud.get_promotion(db=db, promotion_id=promotion_id)
    if not promotion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Promotion non trouvée"
        )
    return promotion

@router.post("/", response_model=PromotionResponse)
async def create_promotion(
    promotion: PromotionCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_restaurant_user)
):
    """Crée une nouvelle promotion"""
    try:
        # Vérifier que le restaurant appartient à l'utilisateur
        if promotion.restaurant_id != current_user.restaurant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Vous ne pouvez créer des promotions que pour votre restaurant"
            )
        
        # Vérifier que le plat appartient au restaurant
        if promotion.dish_id:
            dish = db.query(Dish).filter(
                Dish.id == promotion.dish_id,
                Dish.restaurant_id == promotion.restaurant_id
            ).first()
            if not dish:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Le plat spécifié n'appartient pas à ce restaurant"
                )
        
        created_promotion = promotion_crud.create_promotion(db=db, promotion=promotion)
        return created_promotion
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la création de la promotion: {str(e)}"
        )

@router.put("/{promotion_id}", response_model=PromotionResponse)
async def update_promotion(
    promotion_id: int,
    promotion_update: PromotionUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_restaurant_user)
):
    """Met à jour une promotion"""
    try:
        # Vérifier que la promotion existe et appartient au restaurant
        existing_promotion = promotion_crud.get_promotion(db=db, promotion_id=promotion_id)
        if not existing_promotion:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Promotion non trouvée"
            )
        
        if existing_promotion.restaurant_id != current_user.restaurant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Vous ne pouvez modifier que les promotions de votre restaurant"
            )
        
        updated_promotion = promotion_crud.update_promotion(
            db=db, 
            promotion_id=promotion_id, 
            promotion_update=promotion_update
        )
        return updated_promotion
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la mise à jour de la promotion: {str(e)}"
        )

@router.delete("/{promotion_id}")
async def delete_promotion(
    promotion_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_restaurant_user)
):
    """Supprime une promotion"""
    try:
        # Vérifier que la promotion existe et appartient au restaurant
        existing_promotion = promotion_crud.get_promotion(db=db, promotion_id=promotion_id)
        if not existing_promotion:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Promotion non trouvée"
            )
        
        if existing_promotion.restaurant_id != current_user.restaurant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Vous ne pouvez supprimer que les promotions de votre restaurant"
            )
        
        promotion_crud.delete_promotion(db=db, promotion_id=promotion_id)
        return {"message": "Promotion supprimée avec succès"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la suppression de la promotion: {str(e)}"
        )

@router.patch("/{promotion_id}/status")
async def update_promotion_status(
    promotion_id: int,
    status: PromotionStatus,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_restaurant_user)
):
    """Met à jour le statut d'une promotion"""
    try:
        # Vérifier que la promotion existe et appartient au restaurant
        existing_promotion = promotion_crud.get_promotion(db=db, promotion_id=promotion_id)
        if not existing_promotion:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Promotion non trouvée"
            )
        
        if existing_promotion.restaurant_id != current_user.restaurant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Vous ne pouvez modifier que les promotions de votre restaurant"
            )
        
        updated_promotion = promotion_crud.update_promotion_status(
            db=db, 
            promotion_id=promotion_id, 
            new_status=status
        )
        return updated_promotion
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la mise à jour du statut: {str(e)}"
        )

@router.post("/{promotion_id}/use")
async def use_promotion(
    promotion_id: int,
    db: Session = Depends(get_db)
):
    """Utilise une promotion (incrémente le compteur d'utilisation)"""
    try:
        promotion = promotion_crud.get_promotion(db=db, promotion_id=promotion_id)
        if not promotion:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Promotion non trouvée"
            )
        
        if not promotion.is_valid():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cette promotion n'est plus valide"
            )
        
        promotion_crud.increment_promotion_usage(db=db, promotion_id=promotion_id)
        return {"message": "Promotion utilisée avec succès"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de l'utilisation de la promotion: {str(e)}"
        )

@router.get("/restaurant/{restaurant_id}", response_model=List[PromotionResponse])
async def get_restaurant_promotions(
    restaurant_id: int,
    active_only: bool = Query(True, description="Afficher seulement les promotions actives"),
    db: Session = Depends(get_db)
):
    """Récupère les promotions d'un restaurant spécifique"""
    try:
        promotions = promotion_crud.get_restaurant_promotions(
            db=db, 
            restaurant_id=restaurant_id, 
            active_only=active_only
        )
        return promotions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des promotions du restaurant: {str(e)}"
        )

@router.get("/featured/", response_model=List[PromotionResponse])
async def get_featured_promotions(
    limit: int = Query(10, ge=1, le=50, description="Nombre de promotions à récupérer"),
    db: Session = Depends(get_db)
):
    """Récupère les promotions mises en avant"""
    try:
        promotions = promotion_crud.get_featured_promotions(db=db, limit=limit)
        return promotions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des promotions mises en avant: {str(e)}"
        )

@router.get("/stats/overview", response_model=PromotionStats)
async def get_promotion_stats(
    restaurant_id: Optional[int] = Query(None, description="ID du restaurant pour les statistiques"),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_restaurant_user)
):
    """Récupère les statistiques des promotions"""
    try:
        # Si restaurant_id n'est pas fourni, utiliser celui de l'utilisateur connecté
        if not restaurant_id:
            restaurant_id = current_user.restaurant_id
        
        # Vérifier que l'utilisateur peut accéder aux statistiques de ce restaurant
        if restaurant_id != current_user.restaurant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Vous ne pouvez accéder qu'aux statistiques de votre restaurant"
            )
        
        stats = promotion_crud.get_promotion_stats(db=db, restaurant_id=restaurant_id)
        return stats
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des statistiques: {str(e)}"
        )

# Endpoints pour les clients (sans authentification)
@router.get("/public/", response_model=List[PromotionResponse])
async def get_public_promotions(
    restaurant_id: Optional[int] = Query(None, description="Filtrer par restaurant"),
    limit: int = Query(20, ge=1, le=100, description="Nombre de promotions à récupérer"),
    db: Session = Depends(get_db)
):
    """Récupère les promotions publiques (pour les clients)"""
    try:
        promotions = promotion_crud.get_public_promotions(
            db=db, 
            restaurant_id=restaurant_id, 
            limit=limit
        )
        return promotions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des promotions publiques: {str(e)}"
        )

@router.get("/public/featured/", response_model=List[PromotionResponse])
async def get_public_featured_promotions(
    limit: int = Query(6, ge=1, le=20, description="Nombre de promotions à récupérer"),
    db: Session = Depends(get_db)
):
    """Récupère les promotions mises en avant publiques"""
    try:
        promotions = promotion_crud.get_public_featured_promotions(db=db, limit=limit)
        return promotions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des promotions mises en avant: {str(e)}"
        )



