from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer
from pydantic import BaseModel
from typing import Optional, List
import stripe
import os
from dotenv import load_dotenv
from sqlalchemy.orm import Session
import main_services as services
from structure.models import StripePayment, Order, User, Restaurant, Wallet, Dish, Commission
from structure.schemas import OrderCreate, OrderRead
from datetime import datetime
from decimal import Decimal

# Charger les variables d'environnement
load_dotenv()

# Configuration Stripe
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

router = APIRouter(prefix="/api/stripe", tags=["stripe"])

# Modèles de données
class PaymentIntentRequest(BaseModel):
    amount: int  # Montant en centimes
    currency: str = "eur"
    description: Optional[str] = None
    metadata: Optional[dict] = None
    # Informations de commande
    items: List[dict]  # [{dish_id, quantity, supplements}]
    delivery_address: str
    delivery_instructions: Optional[str] = None
    user_id: Optional[int] = None

class PaymentConfirmRequest(BaseModel):
    payment_intent_id: str
    payment_method_id: str

class PaymentResponse(BaseModel):
    client_secret: str
    payment_intent_id: str
    status: str
    order_id: Optional[int] = None

# Endpoint pour créer un PaymentIntent et une commande
@router.post("/create-payment-intent", response_model=PaymentResponse)
async def create_payment_intent(request: PaymentIntentRequest, db: Session = Depends(services.get_database)):
    try:
        # Vérifier que Stripe est configuré
        if not stripe.api_key:
            raise HTTPException(status_code=500, detail="Stripe non configuré")
        
        # 1. Identifier le restaurant et calculer le montant total avec suppléments
        restaurant_id = None
        calculated_total = Decimal(0)
        
        if request.items:
            for item in request.items:
                dish_id = item.get('dish_id')
                quantity = item.get('quantity', 1)
                
                if dish_id:
                    # Récupérer le plat
                    dish = db.query(Dish).filter(Dish.id == dish_id).first()
                    if dish:
                        if not restaurant_id:
                            restaurant_id = dish.restaurant_id
                            print(f"Restaurant identifie: {restaurant_id}")
                        
                        # Prix de base du plat
                        item_total = Decimal(dish.price) * quantity
                        
                        # Ajouter les suppléments si présents
                        if 'supplements' in item and item['supplements']:
                            for supplement_data in item['supplements']:
                                supplement_id = supplement_data.get('supplement_id') or supplement_data.get('id')
                                supplement_qty = supplement_data.get('quantity', 1)
                                
                                if supplement_id:
                                    # Récupérer le supplément
                                    from structure.models import Supplement
                                    supplement = db.query(Supplement).filter(Supplement.id == supplement_id).first()
                                    if supplement:
                                        item_total += Decimal(supplement.price) * supplement_qty
                                        print(f"Supplement ajoute: {supplement.name} x{supplement_qty} = {supplement.price * supplement_qty}€")
                        
                        calculated_total += item_total
                        print(f"Item {dish.name} x{quantity}: {item_total}€")

        # 2. Calculer les commissions
        total_amount = calculated_total  # Utiliser le montant calculé avec suppléments
        commission_rate = Decimal(0.15)  # 15% de commission par défaut
        commission_amount = total_amount * commission_rate
        restaurant_amount = total_amount - commission_amount
        
        print(f"Calcul final: Total={total_amount}€, Commission={commission_amount}€, Restaurant={restaurant_amount}€")

        # 3. Créer la commande en base
        try:
            order = Order(
                customer_id=request.user_id,  # Peut être NULL pour les guests
                status="pending",
                address=request.delivery_address,
                phone="",  # TODO: Récupérer depuis les données de livraison
                email="",  # TODO: Récupérer depuis les données de livraison
                paid=False,  # Pas encore payée
                created=datetime.utcnow(),
                updated=datetime.utcnow()
            )
            
            db.add(order)
            db.commit()
            db.refresh(order)
            order_id = order.id
            
            # 4. Créer les OrderItems avec suppléments
            from structure.models import OrderItem, OrderItemSupplement
            for item in request.items:
                dish_id = item.get('dish_id')
                quantity = item.get('quantity', 1)
                
                if dish_id:
                    dish = db.query(Dish).filter(Dish.id == dish_id).first()
                    if dish:
                        # Calculer le prix unitaire (plat + suppléments)
                        unit_price = Decimal(dish.price)
                        if 'supplements' in item and item['supplements']:
                            for supplement_data in item['supplements']:
                                supplement_id = supplement_data.get('supplement_id') or supplement_data.get('id')
                                supplement_qty = supplement_data.get('quantity', 1)
                                
                                if supplement_id:
                                    from structure.models import Supplement
                                    supplement = db.query(Supplement).filter(Supplement.id == supplement_id).first()
                                    if supplement:
                                        unit_price += Decimal(supplement.price) * supplement_qty
                        
                        # Créer l'OrderItem
                        order_item = OrderItem(
                            order_id=order_id,
                            dish_id=dish_id,
                            quantity=quantity,
                            unit_price=float(unit_price),
                            total_price=float(unit_price * quantity),
                            address=request.delivery_address,
                            phone="",
                            email=""
                        )
                        db.add(order_item)
                        db.flush()  # Pour obtenir l'ID
                        
                        # Créer les OrderItemSupplements
                        if 'supplements' in item and item['supplements']:
                            for supplement_data in item['supplements']:
                                supplement_id = supplement_data.get('supplement_id') or supplement_data.get('id')
                                supplement_qty = supplement_data.get('quantity', 1)
                                
                                if supplement_id:
                                    from structure.models import Supplement
                                    supplement = db.query(Supplement).filter(Supplement.id == supplement_id).first()
                                    if supplement:
                                        order_item_supplement = OrderItemSupplement(
                                            order_item_id=order_item.id,
                                            supplement_id=supplement_id,
                                            quantity=supplement_qty,
                                            unit_price=float(supplement.price),
                                            total_price=float(supplement.price * supplement_qty)
                                        )
                                        db.add(order_item_supplement)
            
            db.commit()
            print(f"Commande creee avec ID: {order_id} et {len(request.items)} items")
            
        except Exception as e:
            print(f"Erreur creation commande: {e}")
            order_id = None
        
        # 4. Créer le PaymentIntent Stripe
        # Gérer les utilisateurs guests (user_id peut être NULL)
        metadata = {
            "order_id": order_id,
            "delivery_address": request.delivery_address,
            "restaurant_id": str(restaurant_id) if restaurant_id else None
        }
        
        # Ajouter user_id seulement s'il est fourni
        if request.user_id:
            metadata["user_id"] = request.user_id
        
        payment_intent = stripe.PaymentIntent.create(
            amount=request.amount,
            currency=request.currency,
            description=request.description or "Paiement Afrodine",
            metadata=metadata,
            automatic_payment_methods={
                'enabled': True,
            },
        )
        
        # 5. Enregistrer le paiement en base avec les commissions
        stripe_payment = StripePayment(
            payment_intent_id=payment_intent.id,
            order_id=order_id,
            user_id=request.user_id,
            restaurant_id=restaurant_id,
            amount=total_amount,  # Montant total
            currency=request.currency,
            status="pending",
            delivery_address=request.delivery_address,
            delivery_instructions=request.delivery_instructions,
            restaurant_amount=restaurant_amount,  # Montant pour le restaurant (après commission)
            application_fee=commission_amount  # Commission de la plateforme
        )
        
        db.add(stripe_payment)
        db.commit()
        db.refresh(stripe_payment)
        
        return PaymentResponse(
            client_secret=payment_intent.client_secret,
            payment_intent_id=payment_intent.id,
            status=payment_intent.status,
            order_id=order_id
        )
        
    except stripe.error.StripeError as e:
        raise HTTPException(status_code=400, detail=f"Erreur Stripe: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur serveur: {str(e)}")

# Endpoint pour confirmer un paiement et mettre à jour les wallets
@router.post("/confirm-payment")
async def confirm_payment(request: PaymentConfirmRequest, db: Session = Depends(services.get_database)):
    try:
        # 1. Récupérer le PaymentIntent Stripe
        payment_intent = stripe.PaymentIntent.retrieve(request.payment_intent_id)
        
        # 2. Confirmer le paiement
        payment_intent = stripe.PaymentIntent.confirm(
            request.payment_intent_id,
            payment_method=request.payment_method_id
        )
        
        if payment_intent.status == "succeeded":
            # 3. Mettre à jour le statut du paiement en base
            stripe_payment = db.query(StripePayment).filter(
                StripePayment.payment_intent_id == request.payment_intent_id
            ).first()
            
            if stripe_payment:
                stripe_payment.status = "succeeded"
                stripe_payment.payment_method = "card"
                stripe_payment.updated_at = datetime.utcnow()
                
                # 4. Mettre à jour le statut de la commande
                if stripe_payment.order_id:
                    order = db.query(Order).filter(Order.id == stripe_payment.order_id).first()
                    if order:
                        order.status = "paid"  # Statut de la commande
                        order.paid = True  # Marquer comme payée
                        order.paid_at = datetime.utcnow()  # Date de paiement
                        order.paid_amount = float(stripe_payment.amount)  # Montant payé
                        order.updated_at = datetime.utcnow()
                        print(f"Commande {order.id} marquee comme payee")
                    else:
                        print(f"Commande {stripe_payment.order_id} non trouvee")
                else:
                    print("Aucune commande associee au paiement")
                
                # 5. Créer l'enregistrement de commission
                if stripe_payment.restaurant_id and stripe_payment.order_id:
                    commission = Commission(
                        order_id=stripe_payment.order_id,
                        restaurant_id=stripe_payment.restaurant_id,
                        stripe_payment_id=stripe_payment.id,
                        order_amount=float(stripe_payment.amount),
                        commission_rate=0.15,  # 15% de commission
                        commission_amount=float(stripe_payment.application_fee),
                        restaurant_amount=float(stripe_payment.restaurant_amount),
                        status="processed"
                    )
                    db.add(commission)
                    print(f"Commission creee: {commission.commission_amount}€ pour le restaurant {stripe_payment.restaurant_id}")
                
                # 6. Mettre à jour le wallet du restaurant (crédit)
                if stripe_payment.restaurant_id:
                    # Créer le wallet s'il n'existe pas
                    restaurant_wallet = db.query(Wallet).filter(Wallet.restaurant_id == stripe_payment.restaurant_id).first()
                    if not restaurant_wallet:
                        restaurant_wallet = Wallet(
                            restaurant_id=stripe_payment.restaurant_id,
                            balance=0.0
                        )
                        db.add(restaurant_wallet)
                        print(f"Wallet restaurant {stripe_payment.restaurant_id} cree")
                    
                    # Créditer le wallet
                    restaurant_wallet.balance += float(stripe_payment.restaurant_amount)
                    restaurant_wallet.updated_at = datetime.utcnow()
                    print(f"Wallet restaurant {stripe_payment.restaurant_id} credite de {stripe_payment.restaurant_amount}€")
                else:
                    print("Aucun restaurant_id - Pas de credit de wallet")
                
                db.commit()
        
        return {
            "status": "success",
            "payment_intent_id": payment_intent.id,
            "payment_status": payment_intent.status,
            "amount": payment_intent.amount,
            "currency": payment_intent.currency
        }
        
    except stripe.error.StripeError as e:
        raise HTTPException(status_code=400, detail=f"Erreur Stripe: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur serveur: {str(e)}")

# Endpoint pour récupérer le statut d'un paiement
@router.get("/payment-status/{payment_intent_id}")
async def get_payment_status(payment_intent_id: str, db: Session = Depends(services.get_database)):
    try:
        # Récupérer depuis Stripe
        payment_intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        
        # Récupérer depuis la base de données
        stripe_payment = db.query(StripePayment).filter(
            StripePayment.payment_intent_id == payment_intent_id
        ).first()
        
        return {
            "payment_intent_id": payment_intent.id,
            "stripe_status": payment_intent.status,
            "db_status": stripe_payment.status if stripe_payment else None,
            "amount": payment_intent.amount,
            "currency": payment_intent.currency,
            "created": payment_intent.created,
            "order_id": stripe_payment.order_id if stripe_payment else None,
            "user_id": stripe_payment.user_id if stripe_payment else None
        }
        
    except stripe.error.StripeError as e:
        raise HTTPException(status_code=400, detail=f"Erreur Stripe: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur serveur: {str(e)}")

# Endpoint de test pour vérifier la configuration
@router.get("/test")
async def test_stripe_config():
    try:
        if not stripe.api_key:
            return {"status": "error", "message": "Clé Stripe non configurée"}
        
        # Test simple de l'API Stripe
        account = stripe.Account.retrieve()
        
        return {
            "status": "success",
            "message": "Stripe configuré avec succès",
            "account_id": account.id,
            "stripe_version": stripe.api_version
        }
        
    except stripe.error.AuthenticationError:
        return {"status": "error", "message": "Clé Stripe invalide"}
    except Exception as e:
        return {"status": "error", "message": f"Erreur: {str(e)}"} 