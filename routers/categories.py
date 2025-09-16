# routes/dish_categories.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from main_services import get_database
from structure.models import DishCategory
from structure.schemas import DishCategoryCreate, DishCategoryRead,DishCategoryUpdate
import main_services as _services
import structure.models as models
from typing import List

router = APIRouter(prefix="/categories", tags=["categories"])

@router.post("/", response_model=DishCategoryRead)
def create_category(category: DishCategoryCreate, db: Session = Depends(get_database)):
    existing = db.query(DishCategory).filter(DishCategory.name == category.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Category already exists")
    new_category = DishCategory(name=category.name)
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category

@router.get("/", response_model=List[DishCategoryRead])
def list_categories(db: Session = Depends(get_database)):
    return db.query(DishCategory).all()

@router.put("/{category_id}", response_model=DishCategoryRead)
def update_category(category_id: int, data: DishCategoryUpdate,  db: Session = Depends(get_database)):
    category = db.query(DishCategory).filter(DishCategory.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    category.name = data.name
    db.commit()
    db.refresh(category)
    return category

@router.get("/preview", response_model=List[DishCategoryRead])
def get_preview_categories(db: Session = Depends(get_database)):
    return db.query(models.DishCategory).limit(5).all()

@router.delete("/{category_id}")
def delete_category(category_id: int,  db: Session = Depends(get_database)):
    category = db.query(DishCategory).filter(DishCategory.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    db.delete(category)
    db.commit()
    return {"detail": "Category deleted"}