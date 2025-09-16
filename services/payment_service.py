"""
Service de paiement complet pour Afrodine
Gère le flux : Client -> Commission -> Wallet -> Transaction -> Stripe
"""

import stripe
import os
from datetime import datetime
from decimal import Decimal
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_

from structure.models import (
    User, Order, OrderItem, Restaurant, StripePayment, 
    Commission, Wallet, WalletTransaction
)

# Configuration Stripe
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

class PaymentService:
    """Service de gestion des paiements complets"""
    
    def __init__(self, db: Session):
        self.db = db
        self.commission_rate = 0.15  # 15% de commission par défaut
    
    def process_complete_payment(
        self,
        user_id: int,
        restaurant_id: int,
        order_data: Dict[str, Any],
        payment_method_data: Dict[str, Any],
        delivery_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Traite un paiement déjà confirmé par Stripe :
        1. Création de la commande
        2. Création de la commission
        3. Mise à jour des wallets
        4. Enregistrement des transactions
        """
        try:
            # 1. Créer la commande
            print("Debug - Creation de la commande...")
            order = self._create_order(
                user_id, restaurant_id, order_data, delivery_data
            )
            print(f"Debug - Commande creee: {order}")
            
            # 2. Créer un PaymentIntent factice pour la commission (déjà confirmé)
            fake_payment_intent = type('obj', (object,), {
                'id': payment_method_data['payment_intent_id'],
                'status': 'succeeded'
            })
            
            # 3. Créer la commission
            order_amount = float(order_data['total_amount'])
            print(f"Debug - Montant de la commande: {order_amount}")
            commission = self._create_commission(order, fake_payment_intent, restaurant_id, order_amount)
            
            # 4. Mettre à jour les wallets
            self._update_wallets(order, commission)
            
            # 5. Enregistrer les transactions
            self._record_transactions(order, commission)
            
            # 6. Mettre à jour le statut de la commande
            order.status = 'paid'
            order.paid = True
            order.paid_at = datetime.utcnow()
            order.paid_amount = float(order_data['total_amount'])
            order.paid_currency = 'eur'
            
            self.db.commit()
            
            return {
                'success': True,
                'order_id': order.id,
                'payment_intent_id': payment_method_data['payment_intent_id'],
                'commission_id': commission.id,
                'message': 'Paiement traité avec succès'
            }
                
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors du traitement du paiement: {str(e)}")
    
    def _create_order(
        self,
        user_id: int,
        restaurant_id: int,
        order_data: Dict[str, Any],
        delivery_data: Dict[str, Any]
    ) -> Order:
        """Crée une nouvelle commande"""
        order = Order(
            customer_id=user_id,  # Peut être None pour les utilisateurs invités
            address=f"{delivery_data['address']}, {delivery_data['city']} {delivery_data['postal_code']}",
            phone=delivery_data['phone'],
            email=delivery_data.get('email', 'guest@example.com'),  # Email par défaut pour les invités
            status='pending',
            paid=False
        )
        
        self.db.add(order)
        self.db.flush()  # Pour obtenir l'ID de la commande
        
        # Créer les éléments de commande
        for item in order_data['items']:
            # Calculer le prix total avec suppléments
            unit_price = item['price']
            supplements_total = 0
            
            # Créer l'élément de commande
            order_item = OrderItem(
                order_id=order.id,
                dish_id=item['dish_id'],
                quantity=item['quantity'],
                unit_price=unit_price,
                total_price=unit_price * item['quantity']  # Sera mis à jour avec suppléments
            )
            self.db.add(order_item)
            self.db.flush()  # Pour obtenir l'ID de l'élément
            
            # Créer les suppléments de l'élément
            if item.get('supplements') and len(item['supplements']) > 0:
                for supplement_data in item['supplements']:
                    supplement_item = OrderItemSupplement(
                        order_item_id=order_item.id,
                        supplement_id=supplement_data['id'],
                        quantity=supplement_data.get('quantity', 1),
                        unit_price=supplement_data['price'],
                        total_price=supplement_data['price'] * supplement_data.get('quantity', 1)
                    )
                    self.db.add(supplement_item)
                    supplements_total += supplement_item.total_price
            
            # Mettre à jour le prix total de l'élément avec suppléments
            order_item.total_price = (unit_price * item['quantity']) + supplements_total
        
        return order
    
    def _create_stripe_payment_intent(
        self,
        order: Order,
        payment_method_data: Dict[str, Any],
        restaurant_id: int
    ) -> stripe.PaymentIntent:
        """Crée un PaymentIntent Stripe"""
        try:
            # Calculer le montant total
            total_amount = sum(
                item.total_price for item in order.items
            )
            
            # Créer le PaymentIntent
            payment_intent = stripe.PaymentIntent.create(
                amount=int(total_amount * 100),  # Stripe utilise les centimes
                currency='eur',
                metadata={
                    'order_id': str(order.id),
                    'restaurant_id': str(restaurant_id),  # Utiliser le restaurant_id passé en paramètre
                    'user_id': str(order.customer_id) if order.customer_id else 'guest'
                },
                description=f"Commande Afrodine #{order.id}"
            )
            
            return payment_intent
            
        except stripe.error.StripeError as e:
            raise Exception(f"Erreur Stripe: {str(e)}")
    
    def _confirm_stripe_payment(
        self,
        payment_intent: stripe.PaymentIntent,
        payment_method_data: Dict[str, Any]
    ) -> stripe.PaymentIntent:
        """Confirme le paiement Stripe"""
        try:
            # Confirmer le paiement
            confirmed_payment = stripe.PaymentIntent.confirm(
                payment_intent.id,
                payment_method_data={
                    'type': 'card',
                    'card': {
                        'number': payment_method_data['cardNumber'].replace(' ', ''),
                        'exp_month': int(payment_method_data['expiryMonth']),
                        'exp_year': int(payment_method_data['expiryYear']),
                        'cvc': payment_method_data['cvv']
                    },
                    'billing_details': {
                        'name': payment_method_data['cardHolder']
                    }
                }
            )
            
            return confirmed_payment
            
        except stripe.error.StripeError as e:
            raise Exception(f"Erreur de confirmation Stripe: {str(e)}")
    
    def _create_commission(
        self,
        order: Order,
        payment_intent: stripe.PaymentIntent,
        restaurant_id: int,
        order_amount: float = None
    ) -> Commission:
        """Crée une commission pour la commande"""
        # Debug: Vérifier l'ordre et ses éléments
        print(f"Debug - Order object: {order}")
        print(f"Debug - Order type: {type(order)}")
        if order:
            print(f"Debug - Order ID: {order.id}")
            print(f"Debug - Order items: {order.items}")
        else:
            print("Debug - Order is None!")
        
        # Calculer les montants
        if order_amount is None:
            # Utiliser le montant total par défaut
            order_amount = 0.0
            print("Aucun montant fourni, utilisation de 0.0")
        
        print(f"Montant de la commande: {order_amount}")
        commission_amount = order_amount * self.commission_rate
        restaurant_amount = order_amount - commission_amount
        
        # Créer l'enregistrement Stripe
        stripe_payment = StripePayment(
            payment_intent_id=payment_intent.id,
            order_id=order.id,
            user_id=order.customer_id,
            restaurant_id=restaurant_id,  # Utiliser le restaurant_id passé en paramètre
            amount=order_amount,
            currency='eur',
            status='succeeded',
            payment_method='card',
            delivery_address=f"{order.address}",
            application_fee=commission_amount,
            restaurant_amount=restaurant_amount
        )
        
        self.db.add(stripe_payment)
        self.db.flush()
        
        print(f"Debug - StripePayment ID: {stripe_payment.id}")
        print(f"Debug - StripePayment type: {type(stripe_payment)}")
        
        # Créer la commission
        commission = Commission(
            order_id=order.id,
            restaurant_id=restaurant_id,  # Utiliser le restaurant_id passé en paramètre
            stripe_payment_id=stripe_payment.id,
            order_amount=order_amount,
            commission_rate=self.commission_rate,
            commission_amount=commission_amount,
            restaurant_amount=restaurant_amount,
            status='processed',
            processed_at=datetime.utcnow()
        )
        
        self.db.add(commission)
        self.db.flush()
        
        print(f"Debug - Commission ID: {commission.id}")
        print(f"Debug - Commission type: {type(commission)}")
        
        return commission
    
    def _update_wallets(self, order: Order, commission: Commission):
        """Met à jour les wallets du client et du restaurant"""
        print(f"Debug - _update_wallets - Commission ID: {commission.id}")
        print(f"Debug - _update_wallets - Commission restaurant_id: {commission.restaurant_id}")
        
        # Mettre à jour le wallet du restaurant
        restaurant_wallet = self.db.query(Wallet).filter(
            Wallet.restaurant_id == commission.restaurant_id
        ).first()
        
        print(f"Debug - _update_wallets - Restaurant wallet: {restaurant_wallet}")
        
        if restaurant_wallet:
            restaurant_wallet.balance += commission.restaurant_amount
        else:
            # Créer un wallet pour le restaurant s'il n'existe pas
            restaurant_wallet = Wallet(
                restaurant_id=commission.restaurant_id,
                balance=commission.restaurant_amount
            )
            self.db.add(restaurant_wallet)
    
    def _record_transactions(self, order: Order, commission: Commission):
        """Enregistre les transactions dans les wallets"""
        # Transaction pour le restaurant
        restaurant_wallet = self.db.query(Wallet).filter(
            Wallet.restaurant_id == commission.restaurant_id
        ).first()
        
        if restaurant_wallet:
            restaurant_transaction = WalletTransaction(
                wallet_id=restaurant_wallet.id,
                order_id=order.id,
                amount=commission.restaurant_amount,
                type='credit',
                description=f'Paiement commande #{order.id}',
                stripe_payment_intent_id=commission.stripe_payment.payment_intent_id
            )
            self.db.add(restaurant_transaction)
        
        # Transaction pour la commission (débit du restaurant)
        commission_transaction = WalletTransaction(
            wallet_id=restaurant_wallet.id,
            order_id=order.id,
            amount=-commission.commission_amount,
            type='debit',
            description=f'Commission Afrodine - Commande #{order.id}',
            stripe_payment_intent_id=commission.stripe_payment.payment_intent_id
        )
        self.db.add(commission_transaction)
    
    def get_payment_status(self, payment_intent_id: str) -> Dict[str, Any]:
        """Récupère le statut d'un paiement"""
        try:
            payment_intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            
            # Récupérer les informations de la base de données
            stripe_payment = self.db.query(StripePayment).filter(
                StripePayment.payment_intent_id == payment_intent_id
            ).first()
            
            if stripe_payment:
                return {
                    'stripe_status': payment_intent.status,
                    'amount': payment_intent.amount / 100,
                    'currency': payment_intent.currency,
                    'order_id': stripe_payment.order_id,
                    'restaurant_id': stripe_payment.restaurant_id,
                    'commission_amount': stripe_payment.application_fee,
                    'restaurant_amount': stripe_payment.restaurant_amount
                }
            else:
                return {
                    'stripe_status': payment_intent.status,
                    'amount': payment_intent.amount / 100,
                    'currency': payment_intent.currency,
                    'error': 'Paiement non trouvé en base'
                }
                
        except stripe.error.StripeError as e:
            raise Exception(f"Erreur Stripe: {str(e)}")
    
    def get_restaurant_earnings(
        self,
        restaurant_id: int,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Récupère les gains d'un restaurant sur une période"""
        query = self.db.query(Commission).filter(
            Commission.restaurant_id == restaurant_id
        )
        
        if start_date:
            query = query.filter(Commission.created_at >= start_date)
        if end_date:
            query = query.filter(Commission.created_at <= end_date)
        
        commissions = query.all()
        
        total_earnings = sum(c.restaurant_amount for c in commissions)
        total_commission = sum(c.commission_amount for c in commissions)
        total_orders = len(commissions)
        
        return {
            'total_earnings': total_earnings,
            'total_commission': total_commission,
            'total_orders': total_orders,
            'net_earnings': total_earnings - total_commission,
            'commissions': [
                {
                    'id': c.id,
                    'order_id': c.order_id,
                    'amount': c.restaurant_amount,
                    'commission': c.commission_amount,
                    'date': c.created_at
                } for c in commissions
            ]
        }
    
    def get_user_payment_history(
        self,
        user_id: int,
        limit: int = 50
    ) -> Dict[str, Any]:
        """Récupère l'historique des paiements d'un utilisateur"""
        payments = self.db.query(StripePayment).filter(
            StripePayment.user_id == user_id
        ).order_by(StripePayment.created_at.desc()).limit(limit).all()
        
        return {
            'payments': [
                {
                    'id': p.id,
                    'order_id': p.order_id,
                    'amount': p.amount,
                    'currency': p.currency,
                    'status': p.status,
                    'date': p.created_at,
                    'restaurant_id': p.restaurant_id
                } for p in payments
            ],
            'total_count': len(payments)
        }

