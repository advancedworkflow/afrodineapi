#!/usr/bin/env python3
"""
Router pour la gestion des suppléments
"""

from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import structure.models as models
import structure.schemas as schemas
import supplement_services as services
from main_services import get_database

router = APIRouter(prefix="/supplements", tags=["supplements"])


@router.get("/dish/{dish_id}", response_model=List[schemas.SupplementRead])
def get_dish_supplements(dish_id: int, db: Session = Depends(get_database)):
    """Récupère tous les suppléments disponibles pour un plat"""
    # Vérifier que le plat existe
    dish = db.query(models.Dish).filter(models.Dish.id == dish_id).first()
    if not dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Plat avec l'ID {dish_id} non trouvé"
        )
    
    supplements = services.get_dish_supplements(db, dish_id)
    return supplements


@router.post("/calculate-item-price")
def calculate_item_price(
    request_data: dict,
    db: Session = Depends(get_database)
):
    """Calcule le prix d'un item avec ses suppléments"""
    dish_id = request_data.get("dish_id")
    quantity = request_data.get("quantity", 1)
    supplements = request_data.get("supplements", [])
    
    # Vérifier que le plat existe
    dish = db.query(models.Dish).filter(models.Dish.id == dish_id).first()
    if not dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Plat avec l'ID {dish_id} non trouvé"
        )
    
    # Valider les suppléments
    if not services.validate_supplements(db, dish_id, supplements):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un ou plusieurs suppléments ne sont pas valides pour ce plat"
        )
    
    # Calculer le prix
    prices = services.calculate_item_total_price(dish, quantity, supplements)
    
    return {
        "dish_id": dish_id,
        "dish_name": dish.name,
        "dish_price": prices["unit_price"],
        "quantity": quantity,
        "supplements": supplements,
        "supplements_total": prices["supplements_total"],
        "item_total": prices["total_price"]
    }


@router.post("/calculate-cart-total")
def calculate_cart_total(cart_items: List[Dict[str, Any]], db: Session = Depends(get_database)):
    """Calcule le total du panier avec suppléments"""
    # Valider chaque item du panier
    for item in cart_items:
        dish_id = item.get('dish_id')
        supplements = item.get('supplements', [])
        
        if dish_id:
            # Vérifier que le plat existe
            dish = db.query(models.Dish).filter(models.Dish.id == dish_id).first()
            if not dish:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Plat avec l'ID {dish_id} non trouvé"
                )
            
            # Valider les suppléments
            if not services.validate_supplements(db, dish_id, supplements):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Suppléments invalides pour le plat {dish_id}"
                )
            
            # Mettre à jour le prix du plat dans l'item
            item['dish_price'] = float(dish.price)
    
    # Calculer le total
    totals = services.calculate_cart_total(cart_items)
    
    return {
        "cart_items": cart_items,
        "subtotal": totals["subtotal"],
        "supplements_total": totals["supplements_total"],
        "total": totals["total"]
    }


@router.get("/{supplement_id}", response_model=schemas.SupplementRead)
def get_supplement(supplement_id: int, db: Session = Depends(get_database)):
    """Récupère un supplément par son ID"""
    supplement = db.query(models.Supplement).filter(models.Supplement.id == supplement_id).first()
    if not supplement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Supplément avec l'ID {supplement_id} non trouvé"
        )
    return supplement


@router.post("/", response_model=schemas.SupplementRead)
def create_supplement(
    supplement: schemas.SupplementCreate,
    db: Session = Depends(get_database)
):
    """Crée un nouveau supplément"""
    # Vérifier que le plat existe
    dish = db.query(models.Dish).filter(models.Dish.id == supplement.dish_id).first()
    if not dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Plat avec l'ID {supplement.dish_id} non trouvé"
        )
    
    db_supplement = models.Supplement(**supplement.dict())
    db.add(db_supplement)
    db.commit()
    db.refresh(db_supplement)
    return db_supplement


@router.put("/{supplement_id}", response_model=schemas.SupplementRead)
def update_supplement(
    supplement_id: int,
    supplement_update: schemas.SupplementUpdate,
    db: Session = Depends(get_database)
):
    """Met à jour un supplément"""
    db_supplement = db.query(models.Supplement).filter(models.Supplement.id == supplement_id).first()
    if not db_supplement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Supplément avec l'ID {supplement_id} non trouvé"
        )
    
    for field, value in supplement_update.dict(exclude_unset=True).items():
        setattr(db_supplement, field, value)
    
    db.commit()
    db.refresh(db_supplement)
    return db_supplement


@router.delete("/{supplement_id}")
def delete_supplement(supplement_id: int, db: Session = Depends(get_database)):
    """Supprime un supplément"""
    db_supplement = db.query(models.Supplement).filter(models.Supplement.id == supplement_id).first()
    if not db_supplement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Supplément avec l'ID {supplement_id} non trouvé"
        )
    
    db.delete(db_supplement)
    db.commit()
    return {"message": "Supplément supprimé avec succès"}












