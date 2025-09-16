"""
Routeur de test pour les promotions (sans enums)
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text

from main_services import get_database as get_db

router = APIRouter(prefix="/promotions", tags=["promotions"])

@router.get("/test/")
async def test_promotions(db: Session = Depends(get_db)):
    """Test simple pour récupérer les promotions"""
    try:
        # Requête SQL directe pour éviter les problèmes d'enum
        result = db.execute(text("SELECT * FROM promotions LIMIT 5"))
        promotions = result.fetchall()
        
        # Convertir en dictionnaires
        result_list = []
        for promo in promotions:
            promo_dict = {
                "id": promo[0],
                "title": promo[1],
                "description": promo[2],
                "short_description": promo[3],
                "promotion_type": promo[4],
                "status": promo[5],
                "dish_id": promo[6],
                "restaurant_id": promo[7],
                "original_price": float(promo[8]) if promo[8] else 0.0,
                "discounted_price": float(promo[9]) if promo[9] else None,
                "discount_percentage": float(promo[10]) if promo[10] else None,
                "discount_amount": float(promo[11]) if promo[11] else None,
                "service_price": float(promo[12]) if promo[12] else 0.0,
                "is_paid_service": promo[13] if promo[13] is not None else False,
                "hourly_rate": float(promo[14]) if promo[14] else 0.0,
                "is_time_based_pricing": promo[15] if promo[15] is not None else False,
                "pricing_unit": promo[16],
                "image_url": promo[17],
                "banner_image_url": promo[18],
                "background_color": promo[19],
                "text_color": promo[20],
                "accent_color": promo[21],
                "start_date": promo[22].isoformat() if promo[22] else None,
                "end_date": promo[23].isoformat() if promo[23] else None,
                "created_at": promo[24].isoformat() if promo[24] else None,
                "updated_at": promo[25].isoformat() if promo[25] else None,
                "max_uses": promo[26],
                "current_uses": promo[27] if promo[27] else 0,
                "min_order_amount": float(promo[28]) if promo[28] else None,
                "priority": promo[29] if promo[29] else 0,
                "is_featured": promo[30] if promo[30] is not None else False,
                "is_active": promo[31] if promo[31] is not None else True
            }
            result_list.append(promo_dict)
        
        return {
            "success": True,
            "count": len(result_list),
            "promotions": result_list
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération des promotions: {str(e)}")

@router.get("/featured-test/")
async def test_featured_promotions(db: Session = Depends(get_db)):
    """Test simple pour récupérer les promotions mises en avant"""
    try:
        # Requête SQL directe pour les promotions mises en avant
        result = db.execute(text("""
            SELECT * FROM promotions 
            WHERE is_featured = true AND is_active = true 
            LIMIT 6
        """))
        promotions = result.fetchall()
        
        # Convertir en dictionnaires
        result_list = []
        for promo in promotions:
            promo_dict = {
                "id": promo[0],
                "title": promo[1],
                "description": promo[2],
                "short_description": promo[3],
                "promotion_type": promo[4],
                "status": promo[5],
                "restaurant_id": promo[7],
                "original_price": float(promo[8]) if promo[8] else 0.0,
                "discounted_price": float(promo[9]) if promo[9] else None,
                "discount_percentage": float(promo[10]) if promo[10] else None,
                "discount_amount": float(promo[11]) if promo[11] else None,
                "service_price": float(promo[12]) if promo[12] else 0.0,
                "is_paid_service": promo[13] if promo[13] is not None else False,
                "hourly_rate": float(promo[14]) if promo[14] else 0.0,
                "is_time_based_pricing": promo[15] if promo[15] is not None else False,
                "pricing_unit": promo[16],
                "image_url": promo[17],
                "background_color": promo[19],
                "text_color": promo[20],
                "accent_color": promo[21],
                "is_featured": promo[30] if promo[30] is not None else False,
                "is_active": promo[31] if promo[31] is not None else True
            }
            result_list.append(promo_dict)
        
        return {
            "success": True,
            "count": len(result_list),
            "promotions": result_list
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération des promotions mises en avant: {str(e)}")


