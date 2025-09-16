"""
Services pour la gestion des plats dans les menus
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional, Dict, Any
from fastapi import HTTPException, status
import structure.models as models
import structure.schemas as schemas


def get_restaurant_menus(db: Session, restaurant_id: int) -> List[models.Menu]:
    """Récupérer tous les menus d'un restaurant"""
    return db.query(models.Menu).filter(models.Menu.restaurant_id == restaurant_id).all()


def get_menu_with_dishes(db: Session, menu_id: int, restaurant_id: int) -> Optional[models.Menu]:
    """Récupérer un menu avec ses plats"""
    menu = db.query(models.Menu).filter(
        and_(models.Menu.id == menu_id, models.Menu.restaurant_id == restaurant_id)
    ).first()
    
    if not menu:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu non trouvé"
        )
    
    return menu


def get_menu_dishes(db: Session, menu_id: int, restaurant_id: int) -> List[models.Dish]:
    """Récupérer tous les plats d'un menu"""
    # Vérifier que le menu appartient au restaurant
    menu = get_menu_with_dishes(db, menu_id, restaurant_id)
    
    # Récupérer les plats via la table de liaison MenuDish
    menu_dishes = db.query(models.MenuDish).filter(models.MenuDish.menu_id == menu_id).all()
    dish_ids = [md.dish_id for md in menu_dishes]
    
    dishes = db.query(models.Dish).filter(
        and_(
            models.Dish.id.in_(dish_ids),
            models.Dish.restaurant_id == restaurant_id
        )
    ).all()
    
    return dishes


def add_dish_to_menu(db: Session, menu_id: int, dish_id: int, restaurant_id: int) -> models.MenuDish:
    """Ajouter un plat à un menu"""
    # Vérifier que le menu appartient au restaurant
    menu = get_menu_with_dishes(db, menu_id, restaurant_id)
    
    # Vérifier que le plat appartient au restaurant
    dish = db.query(models.Dish).filter(
        and_(
            models.Dish.id == dish_id,
            models.Dish.restaurant_id == restaurant_id
        )
    ).first()
    
    if not dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plat non trouvé"
        )
    
    # Vérifier que le plat n'est pas déjà dans le menu
    existing_menu_dish = db.query(models.MenuDish).filter(
        and_(
            models.MenuDish.menu_id == menu_id,
            models.MenuDish.dish_id == dish_id
        )
    ).first()
    
    if existing_menu_dish:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ce plat est déjà dans le menu"
        )
    
    # Ajouter le plat au menu
    menu_dish = models.MenuDish(menu_id=menu_id, dish_id=dish_id)
    db.add(menu_dish)
    db.commit()
    db.refresh(menu_dish)
    
    return menu_dish


def remove_dish_from_menu(db: Session, menu_id: int, dish_id: int, restaurant_id: int) -> bool:
    """Supprimer un plat d'un menu"""
    # Vérifier que le menu appartient au restaurant
    menu = get_menu_with_dishes(db, menu_id, restaurant_id)
    
    # Vérifier que le plat appartient au restaurant
    dish = db.query(models.Dish).filter(
        and_(
            models.Dish.id == dish_id,
            models.Dish.restaurant_id == restaurant_id
        )
    ).first()
    
    if not dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plat non trouvé"
        )
    
    # Trouver et supprimer la liaison
    menu_dish = db.query(models.MenuDish).filter(
        and_(
            models.MenuDish.menu_id == menu_id,
            models.MenuDish.dish_id == dish_id
        )
    ).first()
    
    if not menu_dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ce plat n'est pas dans le menu"
        )
    
    db.delete(menu_dish)
    db.commit()
    
    return True


def get_available_dishes_for_menu(db: Session, menu_id: int, restaurant_id: int) -> List[models.Dish]:
    """Récupérer les plats disponibles pour ajouter à un menu"""
    # Vérifier que le menu appartient au restaurant
    menu = get_menu_with_dishes(db, menu_id, restaurant_id)
    
    # Récupérer tous les plats du restaurant
    all_dishes = db.query(models.Dish).filter(models.Dish.restaurant_id == restaurant_id).all()
    
    # Récupérer les plats déjà dans le menu
    menu_dishes = db.query(models.MenuDish).filter(models.MenuDish.menu_id == menu_id).all()
    menu_dish_ids = [md.dish_id for md in menu_dishes]
    
    # Filtrer les plats disponibles
    available_dishes = [dish for dish in all_dishes if dish.id not in menu_dish_ids]
    
    return available_dishes


def get_menu_statistics(db: Session, menu_id: int, restaurant_id: int) -> Dict[str, Any]:
    """Obtenir les statistiques d'un menu"""
    # Vérifier que le menu appartient au restaurant
    menu = get_menu_with_dishes(db, menu_id, restaurant_id)
    
    # Compter les plats dans le menu
    dish_count = db.query(models.MenuDish).filter(models.MenuDish.menu_id == menu_id).count()
    
    # Calculer le prix total du menu
    menu_dishes = db.query(models.MenuDish).filter(models.MenuDish.menu_id == menu_id).all()
    dish_ids = [md.dish_id for md in menu_dishes]
    
    total_price = 0
    if dish_ids:
        dishes = db.query(models.Dish).filter(models.Dish.id.in_(dish_ids)).all()
        total_price = sum(dish.price for dish in dishes)
    
    # Compter par catégorie
    category_stats = {}
    if dish_ids:
        dishes_with_categories = db.query(models.Dish, models.DishCategory).join(
            models.DishCategory, models.Dish.category_id == models.DishCategory.id, isouter=True
        ).filter(models.Dish.id.in_(dish_ids)).all()
        
        for dish, category in dishes_with_categories:
            category_name = category.name if category else "Sans catégorie"
            if category_name not in category_stats:
                category_stats[category_name] = 0
            category_stats[category_name] += 1
    
    return {
        "menu_id": menu_id,
        "menu_name": menu.name,
        "total_dishes": dish_count,
        "total_price": total_price,
        "average_price": total_price / dish_count if dish_count > 0 else 0,
        "category_distribution": category_stats
    }


def bulk_add_dishes_to_menu(db: Session, menu_id: int, dish_ids: List[int], restaurant_id: int) -> List[models.MenuDish]:
    """Ajouter plusieurs plats à un menu en une fois"""
    # Vérifier que le menu appartient au restaurant
    menu = get_menu_with_dishes(db, menu_id, restaurant_id)
    
    # Vérifier que tous les plats appartiennent au restaurant
    dishes = db.query(models.Dish).filter(
        and_(
            models.Dish.id.in_(dish_ids),
            models.Dish.restaurant_id == restaurant_id
        )
    ).all()
    
    if len(dishes) != len(dish_ids):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Certains plats n'appartiennent pas au restaurant"
        )
    
    # Vérifier les plats déjà dans le menu
    existing_menu_dishes = db.query(models.MenuDish).filter(
        and_(
            models.MenuDish.menu_id == menu_id,
            models.MenuDish.dish_id.in_(dish_ids)
        )
    ).all()
    
    existing_dish_ids = [md.dish_id for md in existing_menu_dishes]
    new_dish_ids = [dish_id for dish_id in dish_ids if dish_id not in existing_dish_ids]
    
    if not new_dish_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tous ces plats sont déjà dans le menu"
        )
    
    # Ajouter les nouveaux plats
    menu_dishes = []
    for dish_id in new_dish_ids:
        menu_dish = models.MenuDish(menu_id=menu_id, dish_id=dish_id)
        db.add(menu_dish)
        menu_dishes.append(menu_dish)
    
    db.commit()
    
    # Rafraîchir les objets
    for menu_dish in menu_dishes:
        db.refresh(menu_dish)
    
    return menu_dishes


def bulk_remove_dishes_from_menu(db: Session, menu_id: int, dish_ids: List[int], restaurant_id: int) -> int:
    """Supprimer plusieurs plats d'un menu en une fois"""
    # Vérifier que le menu appartient au restaurant
    menu = get_menu_with_dishes(db, menu_id, restaurant_id)
    
    # Vérifier que tous les plats appartiennent au restaurant
    dishes = db.query(models.Dish).filter(
        and_(
            models.Dish.id.in_(dish_ids),
            models.Dish.restaurant_id == restaurant_id
        )
    ).all()
    
    if len(dishes) != len(dish_ids):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Certains plats n'appartiennent pas au restaurant"
        )
    
    # Supprimer les liaisons
    deleted_count = db.query(models.MenuDish).filter(
        and_(
            models.MenuDish.menu_id == menu_id,
            models.MenuDish.dish_id.in_(dish_ids)
        )
    ).delete()
    
    db.commit()
    
    return deleted_count 