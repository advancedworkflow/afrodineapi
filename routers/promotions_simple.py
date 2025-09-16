"""
Routeur simplifié pour les promotions
"""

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

router = APIRouter(prefix="/promotions", tags=["promotions"])

@router.get("/", response_model=List[PromotionResponse])
async def get_promotions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    restaurant_id: Optional[int] = None,
    status: Optional[str] = None,
    is_featured: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Récupère la liste des promotions"""
    try:
        query = db.query(Promotion)
        
        if restaurant_id:
            query = query.filter(Promotion.restaurant_id == restaurant_id)
        if status:
            query = query.filter(Promotion.status == status)
        if is_featured is not None:
            query = query.filter(Promotion.is_featured == is_featured)
            
        promotions = query.offset(skip).limit(limit).all()
        
        # Convertir en schémas de réponse
        result = []
        for promo in promotions:
            promo_dict = {
                "id": promo.id,
                "title": promo.title,
                "description": promo.description,
                "short_description": promo.short_description,
                "promotion_type": promo.promotion_type,
                "status": promo.status,
                "dish_id": promo.dish_id,
                "restaurant_id": promo.restaurant_id,
                "original_price": promo.original_price,
                "discounted_price": promo.discounted_price,
                "discount_percentage": promo.discount_percentage,
                "discount_amount": promo.discount_amount,
                "service_price": promo.service_price,
                "is_paid_service": promo.is_paid_service,
                "hourly_rate": promo.hourly_rate,
                "is_time_based_pricing": promo.is_time_based_pricing,
                "pricing_unit": promo.pricing_unit,
                "image_url": promo.image_url,
                "banner_image_url": promo.banner_image_url,
                "background_color": promo.background_color,
                "text_color": promo.text_color,
                "accent_color": promo.accent_color,
                "start_date": promo.start_date,
                "end_date": promo.end_date,
                "created_at": promo.created_at,
                "updated_at": promo.updated_at,
                "max_uses": promo.max_uses,
                "current_uses": promo.current_uses,
                "min_order_amount": promo.min_order_amount,
                "priority": promo.priority,
                "is_featured": promo.is_featured,
                "is_active": promo.is_active,
                "is_valid": True,
                "discount_display": "",
                "remaining_uses": promo.max_uses - promo.current_uses if promo.max_uses else None,
                "total_price": promo.original_price,
                "service_fee_display": "Gratuit",
                "time_based_price_display": "",
                "pricing_rate_display": "",
                "final_price_display": f"{promo.original_price:.2f}€"
            }
            result.append(PromotionResponse(**promo_dict))
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération des promotions: {str(e)}")

@router.get("/featured/", response_model=List[PromotionResponse])
async def get_featured_promotions(
    limit: int = Query(6, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Récupère les promotions mises en avant"""
    try:
        promotions = db.query(Promotion).filter(
            Promotion.is_featured == True,
            Promotion.is_active == True
        ).limit(limit).all()
        
        result = []
        for promo in promotions:
            promo_dict = {
                "id": promo.id,
                "title": promo.title,
                "description": promo.description,
                "short_description": promo.short_description,
                "promotion_type": promo.promotion_type,
                "status": promo.status,
                "dish_id": promo.dish_id,
                "restaurant_id": promo.restaurant_id,
                "original_price": promo.original_price,
                "discounted_price": promo.discounted_price,
                "discount_percentage": promo.discount_percentage,
                "discount_amount": promo.discount_amount,
                "service_price": promo.service_price,
                "is_paid_service": promo.is_paid_service,
                "hourly_rate": promo.hourly_rate,
                "is_time_based_pricing": promo.is_time_based_pricing,
                "pricing_unit": promo.pricing_unit,
                "image_url": promo.image_url,
                "banner_image_url": promo.banner_image_url,
                "background_color": promo.background_color,
                "text_color": promo.text_color,
                "accent_color": promo.accent_color,
                "start_date": promo.start_date,
                "end_date": promo.end_date,
                "created_at": promo.created_at,
                "updated_at": promo.updated_at,
                "max_uses": promo.max_uses,
                "current_uses": promo.current_uses,
                "min_order_amount": promo.min_order_amount,
                "priority": promo.priority,
                "is_featured": promo.is_featured,
                "is_active": promo.is_active,
                "is_valid": True,
                "discount_display": "",
                "remaining_uses": promo.max_uses - promo.current_uses if promo.max_uses else None,
                "total_price": promo.original_price,
                "service_fee_display": "Gratuit",
                "time_based_price_display": "",
                "pricing_rate_display": "",
                "final_price_display": f"{promo.original_price:.2f}€"
            }
            result.append(PromotionResponse(**promo_dict))
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération des promotions mises en avant: {str(e)}")

@router.get("/{promotion_id}", response_model=PromotionResponse)
async def get_promotion(
    promotion_id: int,
    db: Session = Depends(get_db)
):
    """Récupère une promotion par ID"""
    try:
        promotion = db.query(Promotion).filter(Promotion.id == promotion_id).first()
        
        if not promotion:
            raise HTTPException(status_code=404, detail="Promotion non trouvée")
        
        promo_dict = {
            "id": promotion.id,
            "title": promotion.title,
            "description": promotion.description,
            "short_description": promotion.short_description,
            "promotion_type": promotion.promotion_type,
            "status": promotion.status,
            "dish_id": promotion.dish_id,
            "restaurant_id": promotion.restaurant_id,
            "original_price": promotion.original_price,
            "discounted_price": promotion.discounted_price,
            "discount_percentage": promotion.discount_percentage,
            "discount_amount": promotion.discount_amount,
            "service_price": promotion.service_price,
            "is_paid_service": promotion.is_paid_service,
            "hourly_rate": promotion.hourly_rate,
            "is_time_based_pricing": promotion.is_time_based_pricing,
            "pricing_unit": promotion.pricing_unit,
            "image_url": promotion.image_url,
            "banner_image_url": promotion.banner_image_url,
            "background_color": promotion.background_color,
            "text_color": promotion.text_color,
            "accent_color": promotion.accent_color,
            "start_date": promotion.start_date,
            "end_date": promotion.end_date,
            "created_at": promotion.created_at,
            "updated_at": promotion.updated_at,
            "max_uses": promotion.max_uses,
            "current_uses": promotion.current_uses,
            "min_order_amount": promotion.min_order_amount,
            "priority": promotion.priority,
            "is_featured": promotion.is_featured,
            "is_active": promotion.is_active,
            "is_valid": True,
            "discount_display": "",
            "remaining_uses": promotion.max_uses - promotion.current_uses if promotion.max_uses else None,
            "total_price": promotion.original_price,
            "service_fee_display": "Gratuit",
            "time_based_price_display": "",
            "pricing_rate_display": "",
            "final_price_display": f"{promotion.original_price:.2f}€"
        }
        
        return PromotionResponse(**promo_dict)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération de la promotion: {str(e)}")


