from fastapi import APIRouter, status, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import main_services as services
from db import database
import structure.models as models
import structure.schemas as schemas
from main_services import get_current_user, get_database
from typing import List, Optional

router = APIRouter(
    prefix="/client-reviews",
    tags=["Client Reviews"]
)

# -----------------------------
# CLIENT REVIEWS ROUTES
# -----------------------------

@router.post("/", response_model=schemas.ClientReviewRead)
def create_client_review(
    review: schemas.ClientReviewCreate,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Create a new review for a dish or restaurant"""
    # Check if user has a client profile
    client_profile = db.query(models.ProfilClient).filter(
        models.ProfilClient.user_id == current_user.id
    ).first()
    
    if not client_profile:
        raise HTTPException(
            status_code=400, 
            detail="You must have a client profile to create reviews"
        )
    
    # Validate review type
    if review.review_type not in ['dish', 'restaurant']:
        raise HTTPException(
            status_code=400,
            detail="Review type must be 'dish' or 'restaurant'"
        )
    
    # Check if the reviewed object exists
    if review.review_type == 'dish':
        dish = db.query(models.Dish).filter(models.Dish.id == review.reviewed_object_id).first()
        if not dish:
            raise HTTPException(status_code=404, detail="Dish not found")
    else:  # restaurant
        restaurant = db.query(models.Restaurant).filter(models.Restaurant.id == review.reviewed_object_id).first()
        if not restaurant:
            raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # Check if user already reviewed this object
    existing_review = db.query(models.ClientReview).filter(
        models.ClientReview.client_profile_id == client_profile.id,
        models.ClientReview.review_type == review.review_type,
        models.ClientReview.reviewed_object_id == review.reviewed_object_id
    ).first()
    
    if existing_review:
        raise HTTPException(
            status_code=400,
            detail=f"You have already reviewed this {review.review_type}"
        )
    
    # Create the review
    new_review = models.ClientReview(
        client_profile_id=client_profile.id,
        review_type=review.review_type,
        reviewed_object_id=review.reviewed_object_id,
        rating=review.rating,
        comment=review.comment
    )
    
    db.add(new_review)
    db.commit()
    db.refresh(new_review)
    return new_review


@router.get("/", response_model=List[schemas.ClientReviewRead])
def get_client_reviews(
    review_type: Optional[str] = Query(None, description="Filter by review type: 'dish' or 'restaurant'"),
    limit: int = Query(10, ge=1, le=50),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Get all reviews by the current client"""
    client_profile = db.query(models.ProfilClient).filter(
        models.ProfilClient.user_id == current_user.id
    ).first()
    
    if not client_profile:
        raise HTTPException(
            status_code=400,
            detail="You must have a client profile to view reviews"
        )
    
    query = db.query(models.ClientReview).filter(
        models.ClientReview.client_profile_id == client_profile.id
    )
    
    if review_type:
        if review_type not in ['dish', 'restaurant']:
            raise HTTPException(
                status_code=400,
                detail="Review type must be 'dish' or 'restaurant'"
            )
        query = query.filter(models.ClientReview.review_type == review_type)
    
    reviews = query.offset(offset).limit(limit).all()
    return reviews


@router.get("/{review_id}", response_model=schemas.ClientReviewRead)
def get_client_review(
    review_id: int,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Get a specific review by ID"""
    client_profile = db.query(models.ProfilClient).filter(
        models.ProfilClient.user_id == current_user.id
    ).first()
    
    if not client_profile:
        raise HTTPException(
            status_code=400,
            detail="You must have a client profile to view reviews"
        )
    
    review = db.query(models.ClientReview).filter(
        models.ClientReview.id == review_id,
        models.ClientReview.client_profile_id == client_profile.id
    ).first()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    return review


@router.put("/{review_id}", response_model=schemas.ClientReviewRead)
def update_client_review(
    review_id: int,
    review_update: schemas.ClientReviewUpdate,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Update a client review"""
    client_profile = db.query(models.ProfilClient).filter(
        models.ProfilClient.user_id == current_user.id
    ).first()
    
    if not client_profile:
        raise HTTPException(
            status_code=400,
            detail="You must have a client profile to update reviews"
        )
    
    review = db.query(models.ClientReview).filter(
        models.ClientReview.id == review_id,
        models.ClientReview.client_profile_id == client_profile.id
    ).first()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    for field, value in review_update.dict(exclude_unset=True).items():
        setattr(review, field, value)
    
    db.commit()
    db.refresh(review)
    return review


@router.delete("/{review_id}")
def delete_client_review(
    review_id: int,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Delete a client review"""
    client_profile = db.query(models.ProfilClient).filter(
        models.ProfilClient.user_id == current_user.id
    ).first()
    
    if not client_profile:
        raise HTTPException(
            status_code=400,
            detail="You must have a client profile to delete reviews"
        )
    
    review = db.query(models.ClientReview).filter(
        models.ClientReview.id == review_id,
        models.ClientReview.client_profile_id == client_profile.id
    ).first()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    db.delete(review)
    db.commit()
    return {"message": "Review deleted successfully"}


# -----------------------------
# PUBLIC REVIEWS ROUTES
# -----------------------------

@router.get("/public/dishes/{dish_id}", response_model=List[schemas.ClientReviewPublic])
def get_dish_reviews_public(
    dish_id: int,
    limit: int = Query(10, ge=1, le=50),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_database)
):
    """Get all reviews for a specific dish (public)"""
    dish = db.query(models.Dish).filter(models.Dish.id == dish_id).first()
    if not dish:
        raise HTTPException(status_code=404, detail="Dish not found")
    
    reviews = db.query(models.ClientReview).filter(
        models.ClientReview.review_type == 'dish',
        models.ClientReview.reviewed_object_id == dish_id
    ).offset(offset).limit(limit).all()
    
    # Add user_name to each review
    for review in reviews:
        if review.client_profile:
            review.user_name = f"{review.client_profile.first_name} {review.client_profile.last_name}"
        else:
            review.user_name = "Utilisateur anonyme"
    
    return reviews


@router.get("/public/restaurants/{restaurant_id}", response_model=List[schemas.ClientReviewPublic])
def get_restaurant_reviews_public(
    restaurant_id: int,
    limit: int = Query(10, ge=1, le=50),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_database)
):
    """Get all reviews for a specific restaurant (public)"""
    restaurant = db.query(models.Restaurant).filter(models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # Query reviews with client profile information
    reviews = db.query(models.ClientReview).filter(
        models.ClientReview.review_type == 'restaurant',
        models.ClientReview.reviewed_object_id == restaurant_id
    ).offset(offset).limit(limit).all()
    
    # Add user_name to each review
    for review in reviews:
        if review.client_profile:
            review.user_name = f"{review.client_profile.first_name} {review.client_profile.last_name}"
        else:
            review.user_name = "Utilisateur anonyme"
    
    return reviews 