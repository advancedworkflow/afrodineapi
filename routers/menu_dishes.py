"""
Router pour la gestion des plats dans les menus
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from main_services import get_database, get_current_user
import structure.schemas as schemas
import structure.models as models
from menu_services.menu_management_services import (
    get_restaurant_menus,
    get_menu_with_dishes,
    get_menu_dishes,
    add_dish_to_menu,
    remove_dish_from_menu,
    get_available_dishes_for_menu,
    get_menu_statistics,
    bulk_add_dishes_to_menu,
    bulk_remove_dishes_from_menu
)
from security.auth import get_current_restaurant_user, oauth2_restaurant_scheme
from fastapi.security import OAuth2PasswordBearer

router = APIRouter(prefix="/management/menus", tags=["Menu Dishes Management"])


def get_current_restaurant_user_with_db(
    token: str = Depends(oauth2_restaurant_scheme),
    db: Session = Depends(get_database)
) -> models.User:
    """Wrapper pour obtenir l'utilisateur restaurant avec la base de données"""
    # Solution temporaire : décoder le token directement ici
    import jwt as _jwt
    from main_services import SECRET_KEY, ALGORITHM
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Décoder le token pour obtenir l'email
        payload = _jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
            
        # Chercher l'utilisateur par email et type restaurant
        user = db.query(models.User).filter(
            models.User.email == email,
            models.User.profile_type == "restaurant"
        ).first()
        
        if user is None:
            raise credentials_exception
        return user
    except Exception:
        raise credentials_exception


@router.get("/", response_model=List[schemas.MenuRead])
async def get_menus(
    current_user: models.User = Depends(get_current_restaurant_user_with_db),
    db: Session = Depends(get_database)
):
    """Récupérer tous les menus du restaurant"""
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant non trouvé"
        )
    
    return get_restaurant_menus(db, restaurant.id)


@router.get("/{menu_id}", response_model=schemas.MenuWithDishes)
async def get_menu_details(
    menu_id: int,
    current_user: models.User = Depends(get_current_restaurant_user_with_db),
    db: Session = Depends(get_database)
):
    """Récupérer un menu avec ses plats"""
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant non trouvé"
        )
    
    menu = get_menu_with_dishes(db, menu_id, restaurant.id)
    dishes = get_menu_dishes(db, menu_id, restaurant.id)
    
    return {
        **menu.__dict__,
        "dishes": dishes
    }


@router.get("/{menu_id}/dishes", response_model=List[schemas.DishRead])
async def get_menu_dishes_endpoint(
    menu_id: int,
    current_user: models.User = Depends(get_current_restaurant_user_with_db),
    db: Session = Depends(get_database)
):
    """Récupérer tous les plats d'un menu"""
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant non trouvé"
        )
    
    return get_menu_dishes(db, menu_id, restaurant.id)


@router.post("/{menu_id}/dishes", response_model=schemas.MenuDishAdd)
async def add_dish_to_menu_endpoint(
    menu_id: int,
    dish_data: schemas.MenuDishAdd,
    current_user: models.User = Depends(get_current_restaurant_user_with_db),
    db: Session = Depends(get_database)
):
    """Ajouter un plat à un menu"""
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant non trouvé"
        )
    
    menu_dish = add_dish_to_menu(db, menu_id, dish_data.dish_id, restaurant.id)
    return {"dish_id": menu_dish.dish_id}


@router.delete("/{menu_id}/dishes/{dish_id}")
async def remove_dish_from_menu_endpoint(
    menu_id: int,
    dish_id: int,
    current_user: models.User = Depends(get_current_restaurant_user_with_db),
    db: Session = Depends(get_database)
):
    """Supprimer un plat d'un menu"""
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant non trouvé"
        )
    
    remove_dish_from_menu(db, menu_id, dish_id, restaurant.id)
    return {"message": "Plat supprimé du menu avec succès"}


@router.get("/{menu_id}/available-dishes", response_model=List[schemas.DishRead])
async def get_available_dishes(
    menu_id: int,
    current_user: models.User = Depends(get_current_restaurant_user_with_db),
    db: Session = Depends(get_database)
):
    """Récupérer les plats disponibles pour ajouter à un menu"""
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant non trouvé"
        )
    
    return get_available_dishes_for_menu(db, menu_id, restaurant.id)


@router.get("/{menu_id}/statistics", response_model=schemas.MenuStatistics)
async def get_menu_statistics_endpoint(
    menu_id: int,
    current_user: models.User = Depends(get_current_restaurant_user_with_db),
    db: Session = Depends(get_database)
):
    """Obtenir les statistiques d'un menu"""
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant non trouvé"
        )
    
    return get_menu_statistics(db, menu_id, restaurant.id)


@router.post("/{menu_id}/dishes/bulk-add")
async def bulk_add_dishes_to_menu_endpoint(
    menu_id: int,
    dish_data: schemas.MenuDishBulkAdd,
    current_user: models.User = Depends(get_current_restaurant_user_with_db),
    db: Session = Depends(get_database)
):
    """Ajouter plusieurs plats à un menu en une fois"""
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant non trouvé"
        )
    
    menu_dishes = bulk_add_dishes_to_menu(db, menu_id, dish_data.dish_ids, restaurant.id)
    return {
        "message": f"{len(menu_dishes)} plats ajoutés au menu avec succès",
        "added_dishes": [md.dish_id for md in menu_dishes]
    }


@router.delete("/{menu_id}/dishes/bulk-remove")
async def bulk_remove_dishes_from_menu_endpoint(
    menu_id: int,
    dish_data: schemas.MenuDishBulkRemove,
    current_user: models.User = Depends(get_current_restaurant_user_with_db),
    db: Session = Depends(get_database)
):
    """Supprimer plusieurs plats d'un menu en une fois"""
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant non trouvé"
        )
    
    deleted_count = bulk_remove_dishes_from_menu(db, menu_id, dish_data.dish_ids, restaurant.id)
    return {
        "message": f"{deleted_count} plats supprimés du menu avec succès",
        "deleted_count": deleted_count
    } 