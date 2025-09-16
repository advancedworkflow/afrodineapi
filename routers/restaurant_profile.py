"""
Router pour le profil des restaurants
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import structure.models as models
import structure.schemas as schemas
from security.auth import get_current_restaurant_user
from main_services import get_database

router = APIRouter(prefix="/management/profile", tags=["Restaurant Profile"])

@router.get("/")
async def get_restaurant_profile(
    current_user = Depends(get_current_restaurant_user),
    db = Depends(get_database)
):
    """Obtenir le profil du restaurant"""
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant non trouvé"
        )
    
    # Récupérer le profil du restaurant
    profile = db.query(models.RestaurantProfile).filter(
        models.RestaurantProfile.restaurant_id == restaurant.id
    ).first()
    
    if not profile:
        # Créer un profil par défaut si il n'existe pas
        profile = models.RestaurantProfile(
            restaurant_id=restaurant.id,
            bio="",
            address="",
            phone="",
            email=current_user.email,
            website="",
            facebook_url="",
            instagram_url="",
            cuisine_type="",
            delivery_available=False,
            takeaway_available=False,
            dine_in_available=True
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)
    
    return {
        "id": restaurant.id,
        "name": restaurant.name,
        "email": current_user.email,
        "bio": profile.bio or "",
        "address": profile.address or "",
        "phone": profile.phone or "",
        "website": profile.website or "",
        "facebook_url": profile.facebook_url or "",
        "instagram_url": profile.instagram_url or "",
        "cuisine_type": profile.cuisine_type or "",
        "delivery_available": profile.delivery_available,
        "takeaway_available": profile.takeaway_available,
        "dine_in_available": profile.dine_in_available,
        "rating": restaurant.rating or 0.0,
        "review_count": restaurant.review_count or 0
    }

@router.put("/")
async def update_restaurant_profile(
    profile_data: dict,
    current_user = Depends(get_current_restaurant_user),
    db = Depends(get_database)
):
    """Mettre à jour le profil du restaurant"""
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant non trouvé"
        )
    
    # Récupérer ou créer le profil
    profile = db.query(models.RestaurantProfile).filter(
        models.RestaurantProfile.restaurant_id == restaurant.id
    ).first()
    
    if not profile:
        profile = models.RestaurantProfile(restaurant_id=restaurant.id)
        db.add(profile)
    
    # Mettre à jour les champs
    if "name" in profile_data:
        restaurant.name = profile_data["name"]
    if "bio" in profile_data:
        profile.bio = profile_data["bio"]
    if "address" in profile_data:
        profile.address = profile_data["address"]
    if "phone" in profile_data:
        profile.phone = profile_data["phone"]
    if "website" in profile_data:
        profile.website = profile_data["website"]
    if "facebook_url" in profile_data:
        profile.facebook_url = profile_data["facebook_url"]
    if "instagram_url" in profile_data:
        profile.instagram_url = profile_data["instagram_url"]
    if "cuisine_type" in profile_data:
        profile.cuisine_type = profile_data["cuisine_type"]
    if "delivery_available" in profile_data:
        profile.delivery_available = profile_data["delivery_available"]
    if "takeaway_available" in profile_data:
        profile.takeaway_available = profile_data["takeaway_available"]
    if "dine_in_available" in profile_data:
        profile.dine_in_available = profile_data["dine_in_available"]
    
    db.commit()
    db.refresh(profile)
    
    return {
        "message": "Profil mis à jour avec succès",
        "profile": {
            "id": restaurant.id,
            "name": restaurant.name,
            "email": current_user.email,
            "bio": profile.bio or "",
            "address": profile.address or "",
            "phone": profile.phone or "",
            "website": profile.website or "",
            "facebook_url": profile.facebook_url or "",
            "instagram_url": profile.instagram_url or "",
            "cuisine_type": profile.cuisine_type or "",
            "delivery_available": profile.delivery_available,
            "takeaway_available": profile.takeaway_available,
            "dine_in_available": profile.dine_in_available
        }
    }
