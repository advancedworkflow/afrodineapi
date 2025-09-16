from fastapi import APIRouter, status, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import main_services as services
from db import database
import structure.models as models
import structure.schemas as schemas
from main_services import get_current_user, get_database
from typing import List

router = APIRouter(
    prefix="/stripe-connect",
    tags=["Stripe Connect"]
)

# -----------------------------
# STRIPE CONNECT ROUTES
# -----------------------------

@router.post("/accounts", response_model=schemas.StripeConnectAccountRead)
def create_connect_account(
    account_data: schemas.StripeConnectAccountCreate,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Créer un compte Stripe Connect pour un restaurant"""
    # Vérifier que l'utilisateur est propriétaire du restaurant
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.id == account_data.restaurant_id,
        models.Restaurant.user_id == current_user.id
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found or you don't have permission"
        )
    
    result = services.create_stripe_connect_account(account_data.restaurant_id, db)
    
    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
    
    return result["account"]


@router.get("/accounts/{restaurant_id}", response_model=schemas.StripeConnectAccountRead)
def get_connect_account(
    restaurant_id: int,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Récupérer le compte Stripe Connect d'un restaurant"""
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
    
    connect_account = db.query(models.StripeConnectAccount).filter(
        models.StripeConnectAccount.restaurant_id == restaurant_id
    ).first()
    
    if not connect_account:
        raise HTTPException(
            status_code=404,
            detail="Stripe Connect account not found"
        )
    
    return connect_account


@router.post("/accounts/{restaurant_id}/link", response_model=schemas.ConnectAccountLinkResponse)
def create_account_link(
    restaurant_id: int,
    link_data: schemas.ConnectAccountLinkCreate,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Créer un lien d'onboarding pour un compte Stripe Connect"""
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
    
    result = services.create_account_link(
        restaurant_id,
        link_data.refresh_url,
        link_data.return_url,
        db
    )
    
    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
    
    return {
        "url": result["url"],
        "expires_at": result["expires_at"]
    }


@router.get("/accounts/{restaurant_id}/status")
def get_account_status(
    restaurant_id: int,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Récupérer le statut du compte Stripe Connect d'un restaurant"""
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
    
    result = services.get_connect_account_status(restaurant_id, db)
    
    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
    
    return result["account"]


@router.post("/payment-intents")
def create_connect_payment_intent(
    payment_data: schemas.StripeConnectTransferCreate,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Créer un PaymentIntent avec transfert vers un compte Connect"""
    # Vérifier que l'utilisateur est le client de la commande
    order = db.query(models.Order).filter(
        models.Order.id == payment_data.order_id,
        models.Order.customer_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found or you don't have permission"
        )
    
    result = services.create_connect_payment_intent(
        payment_data.order_id,
        payment_data.amount,
        payment_data.application_fee,
        db
    )
    
    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
    
    return {
        "client_secret": result["client_secret"],
        "payment_intent_id": result["payment_intent_id"],
        "amount": result["amount"],
        "application_fee": result["application_fee"]
    }


@router.get("/transfers/{restaurant_id}", response_model=List[schemas.StripeConnectTransferRead])
def get_restaurant_transfers(
    restaurant_id: int,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Récupérer l'historique des transferts d'un restaurant"""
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
    
    transfers = services.get_restaurant_transfers(restaurant_id, db)
    return transfers


@router.get("/earnings/{restaurant_id}")
def get_restaurant_earnings(
    restaurant_id: int,
    days: int = 30,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Récupérer les gains d'un restaurant sur une période"""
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
    
    earnings = services.get_restaurant_earnings(restaurant_id, db, days)
    return earnings


@router.get("/wallet/{restaurant_id}")
def get_restaurant_wallet_info(
    restaurant_id: int,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Récupérer les informations du wallet d'un restaurant"""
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
    
    wallet = services.get_restaurant_wallet(restaurant_id, db)
    if not wallet:
        raise HTTPException(
            status_code=404,
            detail="Wallet not found"
        )
    
    # Récupérer les transactions récentes
    transactions = services.get_wallet_transactions(wallet.id, db)
    
    return {
        "wallet": wallet,
        "recent_transactions": transactions[:10]  # 10 dernières transactions
    }


# =============================================================================
# ROUTES POUR LES PAYOUTS STRIPE CONNECT
# =============================================================================

@router.post("/payouts/{restaurant_id}", response_model=schemas.StripeConnectPayoutRead)
def create_connect_payout(
    restaurant_id: int,
    payout_data: schemas.StripeConnectPayoutCreate,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Créer un payout du compte Connect vers le compte bancaire du restaurant"""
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
    
    result = services.create_connect_payout(restaurant_id, payout_data.amount, db)
    
    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
    
    # Récupérer le payout créé
    payout = db.query(models.StripeConnectPayout).filter(
        models.StripeConnectPayout.stripe_payout_id == result["payout_id"]
    ).first()
    
    return payout


@router.get("/payouts/{restaurant_id}", response_model=List[schemas.StripeConnectPayoutRead])
def get_connect_payouts(
    restaurant_id: int,
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Récupérer l'historique des payouts d'un restaurant"""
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
    
    result = services.get_connect_payouts(restaurant_id, db, limit)
    
    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
    
    # Récupérer les payouts depuis la base de données
    payouts = db.query(models.StripeConnectPayout).filter(
        models.StripeConnectPayout.restaurant_id == restaurant_id
    ).order_by(models.StripeConnectPayout.created_at.desc()).limit(limit).all()
    
    return payouts


@router.get("/balance/{restaurant_id}")
def get_connect_account_balance(
    restaurant_id: int,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Récupérer le solde du compte Connect d'un restaurant"""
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
    
    result = services.get_connect_account_balance(restaurant_id, db)
    
    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
    
    return result


@router.post("/withdraw/{restaurant_id}")
def request_connect_withdrawal(
    restaurant_id: int,
    withdrawal_data: schemas.WithdrawalRequest,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Demander un retrait complet (transfert + payout)"""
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
    
    result = services.process_restaurant_withdrawal_request(
        restaurant_id, 
        withdrawal_data.amount, 
        db
    )
    
    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
    
    return {
        "success": True,
        "transfer_id": result["transfer_id"],
        "payout_id": result["payout_id"],
        "amount": result["amount"],
        "new_balance": result["new_balance"],
        "arrival_date": result["arrival_date"]
    }


@router.post("/transfer/{restaurant_id}")
def transfer_to_connect_account(
    restaurant_id: int,
    transfer_data: dict,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Transférer de l'argent de la plateforme vers le compte Connect du restaurant"""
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
    
    amount = transfer_data.get("amount")
    description = transfer_data.get("description", "Transfert plateforme")
    
    if not amount or amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="Amount must be positive"
        )
    
    result = services.transfer_to_connect_account(
        restaurant_id, 
        amount, 
        description, 
        db
    )
    
    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
    
    return result


@router.put("/kyc/{restaurant_id}")
def update_connect_account_kyc(
    restaurant_id: int,
    kyc_data: dict,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Mettre à jour les informations KYC d'un compte Connect"""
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
    
    result = services.update_connect_account_kyc(restaurant_id, kyc_data, db)
    
    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
    
    return result


@router.get("/dashboard/{restaurant_id}")
def get_restaurant_dashboard(
    restaurant_id: int,
    db: Session = Depends(get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Récupérer le tableau de bord complet d'un restaurant"""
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
    
    # Récupérer les données du dashboard
    wallet = services.get_restaurant_wallet(restaurant_id, db)
    connect_account = db.query(models.StripeConnectAccount).filter(
        models.StripeConnectAccount.restaurant_id == restaurant_id
    ).first()
    
    # Statistiques des 30 derniers jours
    earnings_30d = services.get_restaurant_earnings(restaurant_id, db, 30)
    earnings_7d = services.get_restaurant_earnings(restaurant_id, db, 7)
    
    # Commandes récentes
    recent_orders = db.query(models.Order).join(models.OrderItem).join(models.Dish).filter(
        models.Dish.restaurant_id == restaurant_id,
        models.Order.status.in_(["paid", "preparing", "ready", "delivered"])
    ).order_by(models.Order.created.desc()).limit(10).all()
    
    # Transferts récents
    recent_transfers = services.get_restaurant_transfers(restaurant_id, db)[:5]
    
    return {
        "restaurant": restaurant,
        "wallet": wallet,
        "connect_account": connect_account,
        "earnings": {
            "last_30_days": earnings_30d,
            "last_7_days": earnings_7d
        },
        "recent_orders": recent_orders,
        "recent_transfers": recent_transfers
    } 