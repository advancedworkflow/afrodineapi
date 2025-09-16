from fastapi import APIRouter,status, Depends, HTTPException,Query
from sqlalchemy.orm import Session
import main_services as services
from db import database
import structure.models as models
import structure.schemas as schemas
from main_services import get_current_user
from typing import List,Optional
from main_services import get_database

router = APIRouter(
    prefix="/dishes",
    tags=["Dishes"]
)

# Lister tous les plats
@router.get("/", response_model=List[schemas.DishRead])
def list_all_dishes(db: Session = Depends(services.get_database)):
    return db.query(models.Dish).all()


@router.get("/supplements/{supplement_id}", response_model=schemas.DishRead)
def get_supplement_by_id(supplement_id: int, db: Session = Depends(get_database)):
    supplement = db.query(models.Supplement).filter(models.Supplement.id == supplement_id).first()

    if not supplement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Le supplément avec l'ID {supplement_id} est introuvable."
        )

    return supplement


@router.get("/dishes/{dish_id}/supplements", response_model=list[schemas.SupplementRead])
def get_supplements_for_dish(dish_id: int, db: Session = Depends(get_database)):
    dish = db.query(models.Dish).filter(models.Dish.id == dish_id).first()

    if not dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Le plat avec l'ID {dish_id} est introuvable."
        )

    return dish.supplements

@router.get("/search", response_model=List[schemas.DishOut])
def search_dishes(
    q: str = Query(..., min_length=1),
    category: Optional[str] = None,
    city: Optional[str] = None,
    db: Session = Depends(get_database)
):
    query = db.query(models.Dish).join(models.Restaurant)
    query = query.filter(models.Dish.name.ilike(f"%{q}%"))

    if category:
        query = query.filter(models.Dish.category == category)
    if city:
        query = query.filter(models.Restaurant.city.ilike(f"%{city}%"))

    return query.all()

@router.get("/by_category/{category_id}", response_model=List[schemas.DishOut])
def get_dishes_by_category(category_id: int, db: Session = Depends(get_database)):
    dishes = db.query(models.Dish).filter(models.Dish.category_id == category_id).all()
    return dishes


#  Créer un plat
@router.post("/", response_model=schemas.DishRead)
def create_dish(
    dish_data: schemas.DishCreate,
    db: Session = Depends(services.get_database),
    current_user: models.User = Depends(get_current_user)
):
    # Vérifie que le restaurant appartient à l'utilisateur actuel
    restaurant = db.query(models.Restaurant).filter_by(id=dish_data.restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant non trouvé")
    if restaurant.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès interdit : ce restaurant ne vous appartient pas")

    dish = models.Dish(**dish_data.dict())
    db.add(dish)
    db.commit()
    db.refresh(dish)
    return dish

# Lister les plats d'un restaurant
@router.get("/by-restaurant/{restaurant_id}", response_model=List[schemas.DishRead])
def list_dishes_by_restaurant(
    restaurant_id: int,
    db: Session = Depends(services.get_database)
):
    dishes = db.query(models.Dish).filter_by(restaurant_id=restaurant_id).all()
    return dishes

# Lister les plats d'un restaurant (nouveau chemin)
@router.get("/restaurant/{restaurant_id}", response_model=List[schemas.DishOut])
def get_dishes_by_restaurant(
    restaurant_id: int,
    db: Session = Depends(services.get_database)
):
    """Get all dishes for a specific restaurant"""
    # Vérifier que le restaurant existe
    restaurant = db.query(models.Restaurant).filter(models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # Récupérer tous les plats de ce restaurant
    dishes = db.query(models.Dish).filter(
        models.Dish.restaurant_id == restaurant_id
    ).all()
    
    return [
        {
            "id": dish.id,
            "name": dish.name,
            "description": dish.description,
            "price": dish.price,
            "dish_image_url": dish.dish_image_url,
            "category": {
                "id": dish.category.id if dish.category else None,
                "name": dish.category.name if dish.category else None
            } if dish.category else None,

            "restaurant": {
                "id": restaurant.id,
                "name": restaurant.name
            }
        } for dish in dishes
    ]


#  Mettre à jour un plat
@router.put("/{dish_id}", response_model=schemas.DishRead)
def update_dish(
        dish_id: int,
        dish_data: schemas.DishBase,
        db: Session = Depends(services.get_database),
        current_user: models.User = Depends(get_current_user)
):
    dish = db.query(models.Dish).filter_by(id=dish_id).first()
    if not dish:
        raise HTTPException(status_code=404, detail="Plat non trouvé")

    restaurant = db.query(models.Restaurant).filter_by(id=dish.restaurant_id).first()
    if restaurant.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès interdit : ce plat ne vous appartient pas")

    for key, value in dish_data.dict().items():
        setattr(dish, key, value)

    db.commit()
    db.refresh(dish)
    return dish

@router.get("/{dish_id}", response_model=schemas.DishOut)
def get_dish_by_id(dish_id: int, db: Session = Depends(get_database)):
    dish = db.query(models.Dish).filter(models.Dish.id == dish_id).first()
    if not dish:
        raise HTTPException(status_code=404, detail="Dish not found")
    return dish

@router.get("/similar/{dish_id}", response_model=List[schemas.DishOut])
def get_similar_dishes(dish_id: int, db: Session = Depends(get_database)):
    current_dish = db.query(models.Dish).filter(models.Dish.id == dish_id).first()
    if not current_dish:
        raise HTTPException(status_code=404, detail="Dish not found")

    similar_dishes = (
        db.query(models.Dish)
        .filter(models.Dish.category_id == current_dish.category_id)
        .filter(models.Dish.id != dish_id)
        .limit(5)
        .all()
    )
    return similar_dishes


# Supprimer un plat
@router.delete("/{dish_id}")
def delete_dish(
        dish_id: int,
        db: Session = Depends(services.get_database),
        current_user: models.User = Depends(get_current_user)
):
    dish = db.query(models.Dish).filter_by(id=dish_id).first()
    if not dish:
        raise HTTPException(status_code=404, detail="Plat non trouvé")

    restaurant = db.query(models.Restaurant).filter_by(id=dish.restaurant_id).first()
    if restaurant.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès interdit : ce plat ne vous appartient pas")

    db.delete(dish)
    db.commit()
    return {"message": "Plat supprimé avec succès"}


# ➕ Ajouter un plat à un menu
@router.post("/add-dish-to-menu", response_model=schemas.DishCreate)
def create_dish(dish: schemas.DishCreate, db: Session = Depends(get_database)):
    if not dish.menu_id:
        raise HTTPException(status_code=400, detail="Un menu_id est requis.")

    if dish.menu_id:
        menu = db.query(models.Menu).filter(models.Menu.id == dish.menu_id).first()
        if not menu:
            raise HTTPException(status_code=404, detail="Menu introuvable.")



    new_dish = models.Dish(**dish.dict())
    db.add(new_dish)
    db.commit()
    db.refresh(new_dish)
    return new_dish

@router.get("/by-menu/{menu_id}", response_model=list[schemas.DishRead])
def get_dishes_by_menu(menu_id: int, db: Session = Depends(get_database)):
    dishes = db.query(models.Dish).filter(models.Dish.menu_id == menu_id).all()
    return dishes



# -----------------------------
# CLIENT REVIEWS (COMMENTS)
# -----------------------------
@router.post("/{dish_id}/reviews", response_model=schemas.CommentRead)
def create_dish_review(
    dish_id: int,
    review: schemas.CommentCreate,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    # Check if dish exists
    dish = db.query(models.Dish).filter(models.Dish.id == dish_id).first()
    if not dish:
        raise HTTPException(status_code=404, detail="Dish not found")
    
    # Check if user already reviewed this dish
    existing_review = db.query(models.Comment).filter(
        models.Comment.user_id == current_user.id,
        models.Comment.dish_id == dish_id
    ).first()
    
    if existing_review:
        raise HTTPException(status_code=400, detail="You have already reviewed this dish")
    
    # Create review
    new_review = models.Comment(
        user_id=current_user.id,
        dish_id=dish_id,
        rating=review.rating,
        content=review.content
    )
    db.add(new_review)
    db.commit()
    db.refresh(new_review)
    return new_review

@router.get("/{dish_id}/reviews", response_model=List[schemas.CommentRead])
def get_dish_reviews(
    dish_id: int,
    limit: int = Query(10, ge=1, le=50),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_database)
):
    dish = db.query(models.Dish).filter(models.Dish.id == dish_id).first()
    if not dish:
        raise HTTPException(status_code=404, detail="Dish not found")
    
    reviews = db.query(models.Comment).filter(
        models.Comment.dish_id == dish_id
    ).offset(offset).limit(limit).all()
    
    return reviews

@router.put("/{dish_id}/reviews/{review_id}", response_model=schemas.CommentRead)
def update_dish_review(
    dish_id: int,
    review_id: int,
    review_update: schemas.CommentUpdate,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    review = db.query(models.Comment).filter(
        models.Comment.id == review_id,
        models.Comment.dish_id == dish_id,
        models.Comment.user_id == current_user.id
    ).first()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    for field, value in review_update.dict(exclude_unset=True).items():
        setattr(review, field, value)
    
    db.commit()
    db.refresh(review)
    return review

@router.delete("/{dish_id}/reviews/{review_id}")
def delete_dish_review(
    dish_id: int,
    review_id: int,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    review = db.query(models.Comment).filter(
        models.Comment.id == review_id,
        models.Comment.dish_id == dish_id,
        models.Comment.user_id == current_user.id
    ).first()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    db.delete(review)
    db.commit()
    return {"message": "Review deleted successfully"}

@router.get("/user/reviews", response_model=List[schemas.CommentRead])
def get_user_reviews(
    limit: int = Query(10, ge=1, le=50),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Get all reviews by the current user"""
    reviews = db.query(models.Comment).filter(
        models.Comment.user_id == current_user.id
    ).offset(offset).limit(limit).all()
    
    return reviews
