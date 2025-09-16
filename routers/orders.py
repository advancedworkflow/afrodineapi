from fastapi import APIRouter, Depends, HTTPException,status
from sqlalchemy.orm import Session
from typing import List,Optional

import structure.schemas as _schemas
import main_services as _services
import structure.models as _models
from main_services import get_database
from structure.schemas import OrderWithStripeSecret
router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("/", response_model=OrderWithStripeSecret)
def create_order(
    order_data: _schemas.OrderCreate,
    db: Session = Depends(get_database),
    current_user: _models.User = Depends(_services.get_current_user),
):
    return _services.create_order(order_data, db, current_user)


@router.post("/guest", response_model=OrderWithStripeSecret, status_code=status.HTTP_201_CREATED)
def create_guest_order(
    order_data: _schemas.OrderCreate,
    db: Session = Depends(get_database),
):
    return _services.create_order(order_data, db, user=None)

@router.get("/my", response_model=List[_schemas.OrderRead])
def get_my_orders(
    db: Session = Depends(get_database),
    current_user: _models.User = Depends(_services.get_current_user),
):
    return _services.get_orders_by_user(current_user.id, db)


@router.get("/", response_model=List[_schemas.OrderRead])
def list_all_orders(
    db: Session = Depends(get_database),
):
    return db.query(_models.Order).all()


@router.get("/{order_id}", response_model=_schemas.OrderRead)
def get_order(order_id: int, db: Session = Depends(get_database)):
    order = db.query(_models.Order).filter(_models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order