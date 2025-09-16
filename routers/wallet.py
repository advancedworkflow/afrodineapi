from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import structure.schemas as schemas
import structure.models as models
import main_services as services
from db import database
from main_services import get_current_user

router = APIRouter(
    prefix="/wallet",
    tags=["Wallet"]
)


@router.get("/by-restaurant/{restaurant_id}", response_model=schemas.WalletRead)
def get_restaurant_wallet(restaurant_id: int, db: Session = Depends(services.get_database)):
    wallet = db.query(models.Wallet).filter(models.Wallet.restaurant_id == restaurant_id).first()
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")
    return wallet

@router.post("/by-restaurant/{restaurant_id}", response_model=schemas.WalletRead)
def create_restaurant_wallet(restaurant_id: int, db: Session = Depends(services.get_database)):
    # Vérifier si le restaurant existe
    restaurant = db.query(models.Restaurant).filter(models.Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # Vérifier si le wallet existe déjà
    existing_wallet = db.query(models.Wallet).filter(models.Wallet.restaurant_id == restaurant_id).first()
    if existing_wallet:
        raise HTTPException(status_code=400, detail="Wallet already exists for this restaurant")
    
    # Créer un nouveau wallet
    wallet = models.Wallet(restaurant_id=restaurant_id, balance=0.0)
    db.add(wallet)
    db.commit()
    db.refresh(wallet)
    return wallet

@router.get("/by-restaurant/{restaurant_id}/transactions", response_model=List[schemas.WalletTransactionRead])
def get_restaurant_transactions(restaurant_id: int, db: Session = Depends(services.get_database)):
    transactions = db.query(models.WalletTransaction).filter(
        models.WalletTransaction.restaurant_id == restaurant_id
    ).order_by(models.WalletTransaction.created_at.desc()).all()
    return transactions

@router.post("/by-restaurant/{restaurant_id}/withdraw", response_model=schemas.WalletTransactionRead)
def withdraw_from_wallet(
    restaurant_id: int,
    amount: float,
    description: str = "Retrait",
    db: Session = Depends(services.get_database),
    current_user: models.User = Depends(services.get_current_user)
):
    """Effectue un retrait du portefeuille d'un restaurant"""
    # Vérifier que l'utilisateur est le propriétaire du restaurant
    restaurant = db.query(models.Restaurant).filter_by(id=restaurant_id, user_id=current_user.id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant non trouvé")
    
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Le montant doit être positif")
    
    wallet = services.get_restaurant_wallet(restaurant_id, db)
    transaction = services.debit_wallet(wallet.id, amount, description, db)
    return transaction 