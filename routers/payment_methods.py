from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.orm import Session
import main_services as services
from db import database
import structure.schemas as schemas
from main_services import get_current_user, get_database
import structure.models as models
from typing import List

router = APIRouter(
    prefix="/payment-methods",
    tags=["Payment Methods"]
)

# -----------------------------
# PAYPAL ACCOUNT ROUTES
# -----------------------------

@router.post("/paypal", response_model=dict)
def create_paypal_account(
    paypal_data: schemas.PayPalAccountCreate,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Créer un compte PayPal pour un restaurant"""
    # Vérifier que l'utilisateur est propriétaire du restaurant
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.id == paypal_data.restaurant_id,
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found or you don't have permission"
        )
    
    result = services.create_paypal_account(paypal_data.restaurant_id, paypal_data.paypal_email, db)
    
    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
    
    return result


@router.get("/paypal/{restaurant_id}", response_model=dict)
def get_paypal_account(
    restaurant_id: int,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Récupérer les informations du compte PayPal d'un restaurant"""
    # Vérifier que l'utilisateur est propriétaire du restaurant
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.id == restaurant_id,
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found or you don't have permission"
        )
    
    account = db.query(models.StripeConnectAccount).filter(
        models.StripeConnectAccount.restaurant_id == restaurant_id,
        models.StripeConnectAccount.payment_method == "paypal"
    ).first()
    
    if not account:
        raise HTTPException(
            status_code=404,
            detail="PayPal account not found"
        )
    
    return {
        "paypal_email": account.paypal_email,
        "status": account.status,
        "is_active": account.is_active
    }

# -----------------------------
# BANK ACCOUNT ROUTES
# -----------------------------

@router.post("/bank", response_model=dict)
def create_bank_account(
    bank_data: schemas.BankAccountCreate,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Créer un compte bancaire pour un restaurant"""
    # Vérifier que l'utilisateur est propriétaire du restaurant
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.id == bank_data.restaurant_id,
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found or you don't have permission"
        )
    
    result = services.create_bank_account(bank_data.restaurant_id, bank_data.dict(), db)
    
    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
    
    return result


@router.get("/bank/{restaurant_id}", response_model=schemas.BankAccountRead)
def get_bank_account(
    restaurant_id: int,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Récupérer les informations du compte bancaire d'un restaurant"""
    # Vérifier que l'utilisateur est propriétaire du restaurant
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.id == restaurant_id,
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found or you don't have permission"
        )
    
    bank_account = db.query(models.BankAccount).filter(
        models.BankAccount.restaurant_id == restaurant_id
    ).first()
    
    if not bank_account:
        raise HTTPException(
            status_code=404,
            detail="Bank account not found"
        )
    
    return bank_account


@router.put("/bank/{restaurant_id}", response_model=schemas.BankAccountRead)
def update_bank_account(
    restaurant_id: int,
    bank_data: schemas.BankAccountCreate,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Mettre à jour les informations du compte bancaire d'un restaurant"""
    # Vérifier que l'utilisateur est propriétaire du restaurant
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.id == restaurant_id,
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found or you don't have permission"
        )
    
    bank_account = db.query(models.BankAccount).filter(
        models.BankAccount.restaurant_id == restaurant_id
    ).first()
    
    if not bank_account:
        raise HTTPException(
            status_code=404,
            detail="Bank account not found"
        )
    
    # Mettre à jour les informations
    for field, value in bank_data.dict().items():
        if value is not None:
            setattr(bank_account, field, value)
    
    db.commit()
    db.refresh(bank_account)
    
    return bank_account

# -----------------------------
# PAYMENT METHOD SELECTION
# -----------------------------

@router.get("/{restaurant_id}/available", response_model=List[str])
def get_available_payment_methods(
    restaurant_id: int,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Récupérer les méthodes de paiement disponibles pour un restaurant"""
    # Vérifier que l'utilisateur est propriétaire du restaurant
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.id == restaurant_id,
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found or you don't have permission"
        )
    
    # Méthodes disponibles
    available_methods = ["stripe", "paypal", "bank"]
    
    # Vérifier quelles méthodes sont déjà configurées
    payment_account = db.query(models.StripeConnectAccount).filter(
        models.StripeConnectAccount.restaurant_id == restaurant_id
    ).first()
    
    if payment_account:
        # Retourner la méthode actuellement active
        return [payment_account.payment_method]
    
    return available_methods


@router.post("/{restaurant_id}/switch", response_model=dict)
def switch_payment_method(
    restaurant_id: int,
    method: str,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Changer la méthode de paiement d'un restaurant"""
    # Vérifier que l'utilisateur est propriétaire du restaurant
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.id == restaurant_id,
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found or you don't have permission"
        )
    
    # Vérifier que la méthode est valide
    valid_methods = ["stripe", "paypal", "bank"]
    if method not in valid_methods:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid payment method. Must be one of: {valid_methods}"
        )
    
    # Mettre à jour ou créer le compte de paiement
    payment_account = db.query(models.StripeConnectAccount).filter(
        models.StripeConnectAccount.restaurant_id == restaurant_id
    ).first()
    
    if payment_account:
        payment_account.payment_method = method
        payment_account.is_active = True
        payment_account.status = "active"
        payment_account.charges_enabled = True
        payment_account.payouts_enabled = True
    else:
        payment_account = models.StripeConnectAccount(
            restaurant_id=restaurant_id,
            payment_method=method,
            status="active",
            charges_enabled=True,
            payouts_enabled=True,
            is_active=True
        )
        db.add(payment_account)
    
    db.commit()
    
    return {
        "success": True,
        "message": f"Payment method switched to {method}",
        "method": method
    }
