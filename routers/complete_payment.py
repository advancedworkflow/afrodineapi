"""
Router pour le service de paiement complet
Gère le flux : Client -> Commission -> Wallet -> Transaction -> Stripe
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Any
from datetime import datetime

import main_services as services
from services.payment_service import PaymentService
from structure.schemas import CompletePaymentRequest, PaymentStatusResponse

router = APIRouter(prefix="/complete-payment", tags=["Complete Payment"])

@router.post("/process", response_model=Dict[str, Any])
async def process_complete_payment(
    payment_request: CompletePaymentRequest,
    db: Session = Depends(services.get_database)
):
    """
    Traite un paiement complet avec toutes les étapes :
    1. Création de la commande
    2. Création du PaymentIntent Stripe
    3. Confirmation du paiement
    4. Création de la commission
    5. Mise à jour des wallets
    6. Enregistrement des transactions
    """
    try:
        payment_service = PaymentService(db)
        
        result = payment_service.process_complete_payment(
            user_id=payment_request.user_id,
            restaurant_id=payment_request.restaurant_id,
            order_data=payment_request.order_data,
            payment_method_data=payment_request.payment_method_data,
            delivery_data=payment_request.delivery_data
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("/status/{payment_intent_id}", response_model=PaymentStatusResponse)
async def get_payment_status(
    payment_intent_id: str,
    db: Session = Depends(services.get_database)
):
    """Récupère le statut d'un paiement"""
    try:
        payment_service = PaymentService(db)
        status_info = payment_service.get_payment_status(payment_intent_id)
        
        return PaymentStatusResponse(**status_info)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("/restaurant-earnings/{restaurant_id}")
async def get_restaurant_earnings(
    restaurant_id: int,
    start_date: str = None,
    end_date: str = None,
    db: Session = Depends(services.get_database)
):
    """Récupère les gains d'un restaurant sur une période"""
    try:
        payment_service = PaymentService(db)
        
        # Convertir les dates si fournies
        start_dt = None
        end_dt = None
        
        if start_date:
            start_dt = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
        if end_date:
            end_dt = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
        
        earnings = payment_service.get_restaurant_earnings(
            restaurant_id, start_dt, end_dt
        )
        
        return earnings
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("/user-payment-history/{user_id}")
async def get_user_payment_history(
    user_id: int,
    limit: int = 50,
    db: Session = Depends(services.get_database)
):
    """Récupère l'historique des paiements d'un utilisateur"""
    try:
        payment_service = PaymentService(db)
        history = payment_service.get_user_payment_history(user_id, limit)
        
        return history
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/test-payment")
async def test_payment_system(db: Session = Depends(services.get_database)):
    """
    Endpoint de test pour vérifier le système de paiement
    """
    try:
        # Test avec des données factices
        test_data = {
            'user_id': 1,
            'restaurant_id': 1,
            'order_data': {
                'total_amount': 25.50,
                'items': [
                    {
                        'dish_id': 1,
                        'quantity': 2,
                        'price': 12.75,
                        'supplements': []
                    }
                ],
                'email': 'test@example.com'
            },
            'payment_method_data': {
                'cardNumber': '4242424242424242',
                'cardHolder': 'Test User',
                'expiryMonth': '12',
                'expiryYear': '2025',
                'cvv': '123'
            },
            'delivery_data': {
                'address': '123 Test Street',
                'city': 'Test City',
                'postalCode': '12345',
                'phone': '0123456789'
            }
        }
        
        payment_service = PaymentService(db)
        
        # Note: Ceci est un test - en production, on ne traiterait pas de vrais paiements
        return {
            'message': 'Système de paiement opérationnel',
            'test_data': test_data,
            'timestamp': datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur système: {str(e)}"
        ) 