
# routers/menu.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from main_services import get_database
import structure.schemas as schemas
import structure.models as models
from typing import List,Optional

router = APIRouter(prefix="/menus", tags=["Menus"])

# --- Menu ---
@router.post("/", response_model=schemas.MenuRead)
def create_menu(menu: schemas.MenuCreate, db: Session = Depends(get_database)):
    db_menu = models.Menu(**menu.dict())
    db.add(db_menu)
    db.commit()
    db.refresh(db_menu)
    return db_menu

@router.get("/", response_model=List[schemas.MenuRead])
def get_menus(db: Session = Depends(get_database)):
    return db.query(models.Menu).all()

@router.get("/restaurant/{restaurant_id}", response_model=List[schemas.MenuRead])
def get_menus_by_restaurant(restaurant_id: int, db: Session = Depends(get_database)):
    """Get all menus for a specific restaurant"""
    # Verify the restaurant exists
    restaurant = db.query(models.Restaurant).filter(models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # Get all menus for this restaurant
    menus = db.query(models.Menu).filter(models.Menu.restaurant_id == restaurant_id).all()
    return menus

@router.get("/{menu_id}", response_model=schemas.MenuRead)
def get_menu(menu_id: int, db: Session = Depends(get_database)):
    menu = db.query(models.Menu).filter(models.Menu.id == menu_id).first()
    if not menu:
        raise HTTPException(status_code=404, detail="Menu not found")
    return menu

