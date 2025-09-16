from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from main_services import get_database
from structure import models, schemas
from security.auth import oauth2_scheme

router = APIRouter(
    prefix="/profiles",
    tags=["Profiles"]
)

# Route publique pour récupérer un profil de restaurant par ID
@router.get("/restaurant/{restaurant_id}", response_model=schemas.RestaurantProfileOut)
def get_restaurant_profile_by_id(
    restaurant_id: int,
    db: Session = Depends(get_database)
):
    """Get restaurant profile by restaurant ID (public endpoint)"""
    restaurant = db.query(models.Restaurant).filter(models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    if not restaurant.profile:
        raise HTTPException(status_code=404, detail="Restaurant profile not found")
    
    return restaurant.profile


def get_current_user_dependency(token: str = Depends(oauth2_scheme), db: Session = Depends(get_database)):
    """Wrapper function to get current user with proper dependency injection"""
    from main_services import get_current_user
    return get_current_user(token, db)


@router.get("/client", response_model=schemas.ProfilClientOut)
def get_client_profile(
        db: Session = Depends(get_database),
        current_user: models.User = Depends(get_current_user_dependency)
):
    if current_user.profile_type != "client":
        raise HTTPException(status_code=403, detail="Not a client user.")

    profile = db.query(models.ProfilClient).filter_by(user_id=current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Client profile not found.")
    return profile


@router.get("/restaurant", response_model=schemas.RestaurantProfileOut)
def get_restaurant_profile(
        db: Session = Depends(get_database),
        current_user: models.User = Depends(get_current_user_dependency)
):
    if current_user.profile_type != "restaurant":
        raise HTTPException(status_code=403, detail="Not a restaurant user.")

    restaurant = db.query(models.Restaurant).filter_by(user_id=current_user.id).first()
    if not restaurant or not restaurant.profile:
        raise HTTPException(status_code=404, detail="Restaurant profile not found.")
    return restaurant.profile

# 🔧 Modifier profil client
@router.put("/client", response_model=schemas.ProfilClientOut)
def update_client_profile(
    update_data: schemas.ProfilClientUpdate,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user_dependency)
):
    if current_user.profile_type != "client":
        raise HTTPException(status_code=403, detail="Access denied.")

    profile = db.query(models.ProfilClient).filter_by(user_id=current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    for attr, value in update_data.dict(exclude_unset=True).items():
        setattr(profile, attr, value)

    db.commit()
    db.refresh(profile)
    return profile


# 🔧 Modifier profil restaurant
@router.put("/restaurant", response_model=schemas.RestaurantProfileOut)
def update_restaurant_profile(
    update_data: schemas.RestaurantProfileUpdate,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user_dependency)
):
    if current_user.profile_type != "restaurant":
        raise HTTPException(status_code=403, detail="Access denied.")

    restaurant = db.query(models.Restaurant).filter_by(user_id=current_user.id).first()
    if not restaurant or not restaurant.profile:
        raise HTTPException(status_code=404, detail="Restaurant profile not found")

    profile = restaurant.profile

    for attr, value in update_data.dict(exclude_unset=True).items():
        setattr(profile, attr, value)

    db.commit()
    db.refresh(profile)
    return profile
