from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional
from sqlalchemy import func
from datetime import datetime

import main_services as services
from structure.schemas import (
    RestaurantCreate, RestaurantRead, RestaurantUpdate,
    ReviewCreate, ReviewRead, ReviewUpdate,
    RestaurantImageCreate, RestaurantImageRead,
    RestaurantHoursCreate, RestaurantHoursRead
)
from main_services import create_restaurant, get_all_restaurants, get_current_user
from main_services import get_database
import structure.models as _models

router = APIRouter(prefix="/restaurants", tags=["Restaurants"])

@router.post("/", response_model=RestaurantRead)
def create_restaurant_route(
    restaurant: RestaurantCreate,
    db: Session = Depends(services.get_database),
    current_user: _models.User = Depends(services.get_current_user)
):
    return services.create_restaurant(db, current_user, restaurant)

@router.get("/search", response_model=List[RestaurantRead])
def search_restaurants(
    q: str = Query(..., min_length=1),
    city: Optional[str] = None,
    db: Session = Depends(get_database)
):
    query = db.query(_models.Restaurant)
    query = query.filter(_models.Restaurant.name.ilike(f"%{q}%"))

    if city:
        query = query.filter(_models.Restaurant.city.ilike(f"%{city}%"))

    return query.limit(10).all()

@router.get("/public/{restaurant_id}", response_model=RestaurantRead)
def get_restaurant_by_id(restaurant_id: int, db: Session = Depends(get_database)):
    restaurant = db.query(_models.Restaurant).filter(_models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant

@router.get("/", response_model=List[RestaurantRead])
def list_restaurants(db: Session = Depends(get_database)):
    try:
        restaurants = get_all_restaurants(db)
        return restaurants
    except Exception as e:
        print(f"Error in list_restaurants: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/public/{restaurant_id}", response_model=RestaurantRead)
def update_restaurant(
    restaurant_id: int,
    restaurant_update: RestaurantUpdate,
    db: Session = Depends(get_database),
    current_user: _models.User = Depends(services.get_current_user)
):
    restaurant = db.query(_models.Restaurant).filter(_models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    if restaurant.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this restaurant")
    
    for field, value in restaurant_update.dict(exclude_unset=True).items():
        setattr(restaurant, field, value)
    
    db.commit()
    db.refresh(restaurant)
    return restaurant

# -----------------------------
# REVIEWS
# -----------------------------
@router.post("/{restaurant_id}/reviews", response_model=ReviewRead)
def create_review(
    restaurant_id: int,
    review: ReviewCreate,
    db: Session = Depends(get_database),
    current_user: _models.User = Depends(get_current_user)
):
    # Check if restaurant exists
    restaurant = db.query(_models.Restaurant).filter(_models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # Check if user already reviewed this restaurant
    existing_review = db.query(_models.Review).filter(
        _models.Review.user_id == current_user.id,
        _models.Review.restaurant_id == restaurant_id
    ).first()
    
    if existing_review:
        raise HTTPException(status_code=400, detail="You have already reviewed this restaurant")
    
    # Create review
    new_review = _models.Review(
        user_id=current_user.id,
        restaurant_id=restaurant_id,
        rating=review.rating,
        comment=review.comment
    )
    db.add(new_review)
    
    # Update restaurant rating
    all_reviews = db.query(_models.Review).filter(_models.Review.restaurant_id == restaurant_id).all()
    total_rating = sum(r.rating for r in all_reviews) + review.rating
    restaurant.rating = total_rating / (len(all_reviews) + 1)
    restaurant.review_count = len(all_reviews) + 1
    
    db.commit()
    db.refresh(new_review)
    return new_review

@router.get("/{restaurant_id}/reviews", response_model=List[ReviewRead])
def get_restaurant_reviews(
    restaurant_id: int,
    limit: int = Query(10, ge=1, le=50),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_database)
):
    restaurant = db.query(_models.Restaurant).filter(_models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    reviews = db.query(_models.Review).filter(
        _models.Review.restaurant_id == restaurant_id
    ).offset(offset).limit(limit).all()
    
    return reviews

@router.put("/{restaurant_id}/reviews/{review_id}", response_model=ReviewRead)
def update_review(
    restaurant_id: int,
    review_id: int,
    review_update: ReviewUpdate,
    db: Session = Depends(get_database),
    current_user: _models.User = Depends(get_current_user)
):
    review = db.query(_models.Review).filter(
        _models.Review.id == review_id,
        _models.Review.restaurant_id == restaurant_id,
        _models.Review.user_id == current_user.id
    ).first()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    for field, value in review_update.dict(exclude_unset=True).items():
        setattr(review, field, value)
    
    db.commit()
    db.refresh(review)
    return review

@router.delete("/{restaurant_id}/reviews/{review_id}")
def delete_review(
    restaurant_id: int,
    review_id: int,
    db: Session = Depends(get_database),
    current_user: _models.User = Depends(get_current_user)
):
    review = db.query(_models.Review).filter(
        _models.Review.id == review_id,
        _models.Review.restaurant_id == restaurant_id,
        _models.Review.user_id == current_user.id
    ).first()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    db.delete(review)
    db.commit()
    return {"message": "Review deleted successfully"}

# -----------------------------
# RESTAURANT IMAGES
# -----------------------------
@router.post("/{restaurant_id}/images", response_model=RestaurantImageRead)
def add_restaurant_image(
    restaurant_id: int,
    image: RestaurantImageCreate,
    db: Session = Depends(get_database),
    current_user: _models.User = Depends(get_current_user)
):
    restaurant = db.query(_models.Restaurant).filter(_models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    if restaurant.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to add images to this restaurant")
    
    new_image = _models.RestaurantImage(**image.dict())
    db.add(new_image)
    db.commit()
    db.refresh(new_image)
    return new_image

@router.get("/{restaurant_id}/images", response_model=List[RestaurantImageRead])
def get_restaurant_images(
    restaurant_id: int,
    image_type: Optional[str] = None,
    db: Session = Depends(get_database)
):
    restaurant = db.query(_models.Restaurant).filter(_models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    query = db.query(_models.RestaurantImage).filter(_models.RestaurantImage.restaurant_id == restaurant_id)
    if image_type:
        query = query.filter(_models.RestaurantImage.image_type == image_type)
    
    return query.all()

# -----------------------------
# RESTAURANT HOURS
# -----------------------------
@router.post("/{restaurant_id}/hours", response_model=RestaurantHoursRead)
def add_restaurant_hours(
    restaurant_id: int,
    hours: RestaurantHoursCreate,
    db: Session = Depends(get_database),
    current_user: _models.User = Depends(get_current_user)
):
    restaurant = db.query(_models.Restaurant).filter(_models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    if restaurant.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to add hours to this restaurant")
    
    # Check if hours for this day already exist
    existing_hours = db.query(_models.RestaurantHours).filter(
        _models.RestaurantHours.restaurant_id == restaurant_id,
        _models.RestaurantHours.day_of_week == hours.day_of_week
    ).first()
    
    if existing_hours:
        raise HTTPException(status_code=400, detail="Hours for this day already exist")
    
    new_hours = _models.RestaurantHours(**hours.dict())
    db.add(new_hours)
    db.commit()
    db.refresh(new_hours)
    return new_hours

@router.get("/{restaurant_id}/hours", response_model=List[RestaurantHoursRead])
def get_restaurant_hours(
    restaurant_id: int,
    db: Session = Depends(get_database)
):
    restaurant = db.query(_models.Restaurant).filter(_models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    return db.query(_models.RestaurantHours).filter(
        _models.RestaurantHours.restaurant_id == restaurant_id
    ).all()

# -----------------------------
# SIMILAR RESTAURANTS
# -----------------------------
@router.get("/{restaurant_id}/similar", response_model=List[RestaurantRead])
def get_similar_restaurants(
    restaurant_id: int,
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_database)
):
    restaurant = db.query(_models.Restaurant).filter(_models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # Find restaurants in the same city with similar cuisine type
    similar_restaurants = db.query(_models.Restaurant).filter(
        _models.Restaurant.id != restaurant_id,
        _models.Restaurant.city == restaurant.city
    )
    
    if restaurant.cuisine_type:
        similar_restaurants = similar_restaurants.filter(
            _models.Restaurant.cuisine_type == restaurant.cuisine_type
        )
    
    return similar_restaurants.limit(limit).all()

# -----------------------------
# FAVORITES
# -----------------------------
@router.post("/{restaurant_id}/favorite")
def toggle_restaurant_favorite(
    restaurant_id: int,
    db: Session = Depends(get_database),
    current_user: _models.User = Depends(get_current_user)
):
    restaurant = db.query(_models.Restaurant).filter(_models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # Check if already favorited
    existing_favorite = db.query(_models.Favoris).filter(
        _models.Favoris.user_id == current_user.id,
        _models.Favoris.favorited_object_id == restaurant_id,
        _models.Favoris.favorited_object_type == "restaurant"
    ).first()
    
    if existing_favorite:
        # Remove from favorites
        db.delete(existing_favorite)
        db.commit()
        return {"message": "Restaurant removed from favorites"}
    else:
        # Add to favorites
        new_favorite = _models.Favoris(
            user_id=current_user.id,
            favorited_object_id=restaurant_id,
            favorited_object_type="restaurant"
        )
        db.add(new_favorite)
        db.commit()
        return {"message": "Restaurant added to favorites"}

@router.get("/{restaurant_id}/is-favorite")
def check_restaurant_favorite(
    restaurant_id: int,
    db: Session = Depends(get_database),
    current_user: _models.User = Depends(get_current_user)
):
    favorite = db.query(_models.Favoris).filter(
        _models.Favoris.user_id == current_user.id,
        _models.Favoris.favorited_object_id == restaurant_id,
        _models.Favoris.favorited_object_type == "restaurant"
    ).first()
    
    return {"is_favorite": favorite is not None}

# -----------------------------
# MENUS AND DISHES
# -----------------------------
@router.get("/{restaurant_id}/dishes")
def get_restaurant_dishes(
    restaurant_id: int,
    db: Session = Depends(get_database)
):
    """Get all dishes for a restaurant"""
    restaurant = db.query(_models.Restaurant).filter(_models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    dishes = db.query(_models.Dish).filter(_models.Dish.restaurant_id == restaurant_id).all()
    
    result = []
    for dish in dishes:
        dish_data = {
            "id": dish.id,
            "name": dish.name,
            "description": dish.description,
            "price": dish.price,
            "dish_image_url": dish.dish_image_url,
            "category_id": dish.category_id,
            "restaurant_id": dish.restaurant_id
        }
        
        # Ajouter les informations de catégorie si disponibles
        if hasattr(dish, 'category') and dish.category:
            dish_data["category"] = {
                "id": dish.category.id,
                "name": dish.category.name
            }
        else:
            dish_data["category"] = None
            
        result.append(dish_data)
    
    return result

@router.get("/{restaurant_id}/menus")
def get_restaurant_menus(
    restaurant_id: int,
    db: Session = Depends(get_database)
):
    """Get all menus for a restaurant"""
    restaurant = db.query(_models.Restaurant).filter(_models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    menus = db.query(_models.Menu).filter(_models.Menu.restaurant_id == restaurant_id).all()
    
    return [
        {
            "id": menu.id,
            "name": menu.name,
            "description": menu.description,
            "restaurant_id": menu.restaurant_id
        } for menu in menus
    ]
@router.get("/{restaurant_id}/menus-with-dishes")
def get_restaurant_menus_with_dishes(
    restaurant_id: int,
    db: Session = Depends(get_database)
):
    """Get all menus for a restaurant with their dishes"""
    restaurant = db.query(_models.Restaurant).filter(_models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # Get all menus for this restaurant
    menus = db.query(_models.Menu).filter(_models.Menu.restaurant_id == restaurant_id).all()
    
    # For each menu, get its dishes directly
    menus_with_dishes = []
    for menu in menus:
        # Get dishes that belong to this menu through MenuDish relationship
        dishes = db.query(_models.Dish).join(_models.MenuDish).filter(_models.MenuDish.menu_id == menu.id).all()
        
        menu_data = {
            "id": menu.id,
            "name": menu.name,
            "description": menu.description,
            "dishes": [
                {
                    "id": dish.id,
                    "name": dish.name,
                    "description": dish.description,
                    "price": dish.price,
                    "image_url": dish.image_url,
                    "category": {
                        "id": dish.category.id if dish.category else None,
                        "name": dish.category.name if dish.category else None
                    } if dish.category else None
                } for dish in dishes
            ]
        }
        
        menus_with_dishes.append(menu_data)
    
    return menus_with_dishes

@router.get("/{restaurant_id}/menus/{menu_id}/dishes")
def get_restaurant_menu_with_dishes(
    restaurant_id: int,
    menu_id: int,
    db: Session = Depends(get_database)
):
    """Get a specific menu with its dishes"""
    restaurant = db.query(_models.Restaurant).filter(_models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    menu = db.query(_models.Menu).filter(
        _models.Menu.id == menu_id,
        _models.Menu.restaurant_id == restaurant_id
    ).first()
    
    if not menu:
        raise HTTPException(status_code=404, detail="Menu not found")
    
    # Get dishes for this menu directly
    dishes = db.query(_models.Dish).join(_models.MenuDish).filter(_models.MenuDish.menu_id == menu.id).all()
    
    menu_data = {
        "id": menu.id,
        "name": menu.name,
        "description": menu.description,
        "dishes": [
            {
                "id": dish.id,
                "name": dish.name,
                "description": dish.description,
                "price": dish.price,
                "image_url": dish.image_url,
                "category": {
                    "id": dish.category.id if dish.category else None,
                    "name": dish.category.name if dish.category else None
                } if dish.category else None
            } for dish in dishes
        ]
    }
    
    return menu_data

@router.get("/{restaurant_id}/dishes/category/{category_id}")
def get_restaurant_dishes_by_category(
    restaurant_id: int,
    category_id: int,
    db: Session = Depends(get_database)
):
    """Get dishes for a restaurant by category"""
    restaurant = db.query(_models.Restaurant).filter(_models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # Get dishes that belong to this restaurant and have the specified category
    dishes = db.query(_models.Dish).filter(
        _models.Dish.restaurant_id == restaurant_id,
        _models.Dish.category_id == category_id
    ).all()
    
    return [
        {
            "id": dish.id,
            "name": dish.name,
            "description": dish.description,
            "price": dish.price,
            "image_url": dish.image_url,
            "category": {
                "id": dish.category.id if dish.category else None,
                "name": dish.category.name if dish.category else None
            } if dish.category else None,

        } for dish in dishes
    ]

@router.get("/{restaurant_id}/categories")
def get_restaurant_categories(
    restaurant_id: int,
    db: Session = Depends(get_database)
):
    """Get all categories used by dishes in this restaurant"""
    restaurant = db.query(_models.Restaurant).filter(_models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # Get unique categories from dishes in this restaurant
    categories = db.query(_models.DishCategory).join(_models.Dish).filter(
        _models.Dish.restaurant_id == restaurant_id
    ).distinct().all()
    
    return [
        {
            "id": category.id,
            "name": category.name
        } for category in categories
    ]