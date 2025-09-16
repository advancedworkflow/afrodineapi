from datetime import datetime, date
import sqlalchemy as _sql
import sqlalchemy.orm as _orm
from sqlalchemy.sql import func
from enum import Enum
from db.database import Base
import passlib.hash as _hash
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Numeric, JSON, ForeignKey
from sqlalchemy.orm import relationship, backref
from sqlalchemy.ext.declarative import declarative_base
from decimal import Decimal

### ENUMS ###
class ComplaintStatus(Enum):
    pending = "pending"
    resolved = "resolved"
    rejected = "rejected"


### USER ###
class User(Base):
    __tablename__ = "users"

    id = _sql.Column(_sql.Integer, primary_key=True)
    email = _sql.Column(_sql.String, unique=True, nullable=False)
    hashed_password = _sql.Column(_sql.String, nullable=False)
    profile_type = _sql.Column(_sql.String, nullable=False)  # client | restaurant

    orders = _orm.relationship("Order", back_populates="customer")
    restaurants = _orm.relationship("Restaurant", back_populates="owner", foreign_keys="Restaurant.user_id")
    favorites = _orm.relationship("Favoris", back_populates="user")
    complaints = _orm.relationship("Complaint", back_populates="user", cascade="all, delete")
    client_profile = _orm.relationship("ProfilClient", uselist=False, back_populates="user")
    reviews = _orm.relationship("Review", back_populates="user")
    dish_reviews = _orm.relationship("Comment", back_populates="user")
    # Relations pour les services traiteur (commentées temporairement)
    # catering_bookings = _orm.relationship("CateringBooking", back_populates="customer")
    # catering_reviews = _orm.relationship("CateringReview", back_populates="customer")
    # Relations pour le wallet (commentée car wallets n'a plus de user_id)
    # wallet = _orm.relationship("Wallet", back_populates="user", uselist=False)
    # Relations pour les paiements Stripe
    stripe_payments = _orm.relationship("StripePayment", back_populates="user")

    def verify_password(self, password: str):
        return _hash.bcrypt.verify(password, self.hashed_password)

    @property
    def profile(self):
        return self.client_profile if self.profile_type == "client" else self.restaurant_profile


class ProfilClient(Base):
    __tablename__ = "profil_clients"

    id = _sql.Column(_sql.Integer, primary_key=True)
    user_id = _sql.Column(_sql.Integer, _sql.ForeignKey("users.id"), unique=True)
    first_name = _sql.Column(_sql.String, nullable=False)
    last_name = _sql.Column(_sql.String, nullable=False)
    phone = _sql.Column(_sql.String, nullable=True)
    birth_date = _sql.Column(_sql.Date, nullable=True)
    address = _sql.Column(_sql.String, nullable=True)

    user = _orm.relationship("User", back_populates="client_profile")
    reviews = _orm.relationship("ClientReview", back_populates="client_profile")


class ClientReview(Base):
    __tablename__ = "client_reviews"

    id = _sql.Column(_sql.Integer, primary_key=True)
    client_profile_id = _sql.Column(_sql.Integer, _sql.ForeignKey("profil_clients.id"), nullable=False)
    review_type = _sql.Column(_sql.String, nullable=False)  # 'dish' or 'restaurant'
    reviewed_object_id = _sql.Column(_sql.Integer, nullable=False)  # dish_id or restaurant_id
    rating = _sql.Column(_sql.Integer, nullable=False)  # 1-5 stars
    comment = _sql.Column(_sql.String)
    created_at = _sql.Column(_sql.DateTime, default=datetime.utcnow)
    updated_at = _sql.Column(_sql.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    client_profile = _orm.relationship("ProfilClient", back_populates="reviews")
    # Note: restaurant et dish sont référencés via reviewed_object_id selon review_type
    # Pas de relation directe car c'est un système polymorphique


### ADMIN ###
class Admin(Base):
    __tablename__ = "admins"

    id = _sql.Column(_sql.Integer, primary_key=True)
    email = _sql.Column(_sql.String, unique=True, nullable=False)
    hashed_password = _sql.Column(_sql.String, nullable=False)
    is_superadmin = _sql.Column(_sql.Boolean, default=False)
    created_at = _sql.Column(_sql.DateTime(timezone=True), server_default=func.now())
    updated_at = _sql.Column(_sql.DateTime(timezone=True), onupdate=func.now())


### RESTAURANT ###
class Restaurant(Base):
    __tablename__ = "restaurants"

    id = _sql.Column(_sql.Integer, primary_key=True, index=True)
    user_id = _sql.Column(_sql.Integer, _sql.ForeignKey("users.id"), nullable=False)  # Propriétaire du restaurant
    name = _sql.Column(_sql.String, index=True)
    description = _sql.Column(_sql.Text)
    address = _sql.Column(_sql.String)
    phone = _sql.Column(_sql.String)
    email = _sql.Column(_sql.String)
    cuisine_type = _sql.Column(_sql.String)
    rating = _sql.Column(_sql.Float, default=0.0, nullable=False)
    delivery_fee = _sql.Column(_sql.Float, default=0.0, nullable=False)
    minimum_order = _sql.Column(_sql.Float, default=0.0, nullable=False)
    is_active = _sql.Column(_sql.Boolean, default=True, nullable=False)
    created_at = _sql.Column(_sql.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = _sql.Column(_sql.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Nouveaux champs pour la gestion financière
    balance_pending = _sql.Column(_sql.Float, default=0.0, nullable=False)  # Balance en attente de payout
    balance_available = _sql.Column(_sql.Float, default=0.0, nullable=False)  # Balance disponible pour retrait
    commission_rate = _sql.Column(_sql.Float, default=0.10, nullable=False)  # Taux de commission (10% par défaut)
    
    # Relations
    owner = _orm.relationship("User", back_populates="restaurants")
    dishes = _orm.relationship("Dish", back_populates="restaurant", cascade="all, delete-orphan")
    menus = _orm.relationship("Menu", back_populates="restaurant", cascade="all, delete-orphan")
    reviews = _orm.relationship("Review", back_populates="restaurant", cascade="all, delete-orphan")
    profile = _orm.relationship("RestaurantProfile", back_populates="restaurant", uselist=False)
    images = _orm.relationship("RestaurantImage", back_populates="restaurant", cascade="all, delete-orphan")
    hours = _orm.relationship("RestaurantHours", back_populates="restaurant", cascade="all, delete-orphan")
    stripe_connect_account = _orm.relationship("StripeConnectAccount", back_populates="restaurant", uselist=False)
    stripe_transfers = _orm.relationship("StripeConnectTransfer", back_populates="restaurant")
    stripe_payouts = _orm.relationship("StripeConnectPayout", back_populates="restaurant")
    # Relations pour les paiements Stripe
    stripe_payments = _orm.relationship("StripePayment", back_populates="restaurant")
    # Relations pour les commissions
    commissions = _orm.relationship("Commission", back_populates="restaurant")
    # Relations commentées temporairement pour éviter les erreurs
    # balance_records = _orm.relationship("RestaurantBalance", back_populates="restaurant", cascade="all, delete-orphan")
    # wallet = _orm.relationship("Wallet", back_populates="restaurant", uselist=False)
    # bank_account = _orm.relationship("BankAccount", back_populates="restaurant", cascade="all, delete-orphan")
    # employees = _orm.relationship("Employee", back_populates="restaurant", cascade="all, delete-orphan")
    # orders = _orm.relationship("Order", back_populates="restaurant", cascade="all, delete-orphan")
    # complaints = _orm.relationship("Complaint", back_populates="restaurant", cascade="all, delete-orphan")
    # favorites = _orm.relationship("Favoris", back_populates="restaurant", cascade="all, delete-orphan")
    catering_services = _orm.relationship("CateringService", back_populates="restaurant", cascade="all, delete-orphan")
    # supplements = _orm.relationship("Supplement", back_populates="restaurant", cascade="all, delete-orphan")
    # categories = _orm.relationship("DishCategory", back_populates="restaurant", cascade="all, delete-orphan")
    # Relations commentées temporairement pour éviter les erreurs
    # stripe_transactions = _orm.relationship("StripeTransaction", back_populates="restaurant", cascade="all, delete-orphan")
    # client_reviews sont gérées via le système polymorphique dans ClientReview
    # catering_bookings = _orm.relationship("CateringBooking", back_populates="restaurant", cascade="all, delete-orphan")
    # catering_reviews = _orm.relationship("CateringReview", back_populates="restaurant", cascade="all, delete-orphan")
    # catering_packages = _orm.relationship("CateringPackage", back_populates="restaurant", cascade="all, delete-orphan")
    # catering_promotions = _orm.relationship("CateringPromotion", back_populates="restaurant", cascade="all, delete-orphan")
    # catering_events = _orm.relationship("CateringEvent", back_populates="restaurant", cascade="all, delete-orphan")
    # catering_menus = _orm.relationship("CateringMenu", back_populates="restaurant", cascade="all, delete-orphan")


class RestaurantProfile(Base):
    __tablename__ = "restaurant_profiles"

    id = _sql.Column(_sql.Integer, primary_key=True)
    restaurant_id = _sql.Column(_sql.Integer, _sql.ForeignKey("restaurants.id"), unique=True, nullable=False)
    bio = _sql.Column(_sql.String)
    opening_hours = _sql.Column(_sql.String)
    facebook_link = _sql.Column(_sql.String)
    instagram_link = _sql.Column(_sql.String)
    banner_image_url = _sql.Column(_sql.String)
    logo_url = _sql.Column(_sql.String)
    website_url = _sql.Column(_sql.String)
    delivery_options = _sql.Column(_sql.String)  # "Dine-in, Curbside pickup, Delivery"

    restaurant = _orm.relationship("Restaurant", back_populates="profile")


class RestaurantImage(Base):
    __tablename__ = "restaurant_images"

    id = _sql.Column(_sql.Integer, primary_key=True)
    restaurant_id = _sql.Column(_sql.Integer, _sql.ForeignKey("restaurants.id"), nullable=False)
    image_url = _sql.Column(_sql.String, nullable=False)
    image_type = _sql.Column(_sql.String, default="gallery")  # banner, logo, gallery
    is_primary = _sql.Column(_sql.Boolean, default=False)
    created_at = _sql.Column(_sql.DateTime, default=datetime.utcnow)

    restaurant = _orm.relationship("Restaurant", back_populates="images")


class RestaurantHours(Base):
    __tablename__ = "restaurant_hours"

    id = _sql.Column(_sql.Integer, primary_key=True)
    restaurant_id = _sql.Column(_sql.Integer, _sql.ForeignKey("restaurants.id"), nullable=False)
    day_of_week = _sql.Column(_sql.Integer, nullable=False)  # 0=Monday, 6=Sunday
    open_time = _sql.Column(_sql.String)  # "09:00"
    close_time = _sql.Column(_sql.String)  # "22:00"
    is_closed = _sql.Column(_sql.Boolean, default=False)

    restaurant = _orm.relationship("Restaurant", back_populates="hours")


class Review(Base):
    __tablename__ = "reviews"

    id = _sql.Column(_sql.Integer, primary_key=True)
    user_id = _sql.Column(_sql.Integer, _sql.ForeignKey("users.id"), nullable=False)
    restaurant_id = _sql.Column(_sql.Integer, _sql.ForeignKey("restaurants.id"), nullable=False)
    rating = _sql.Column(_sql.Integer, nullable=False)  # 1-5 stars
    comment = _sql.Column(_sql.String)
    created_at = _sql.Column(_sql.DateTime, default=datetime.utcnow)
    updated_at = _sql.Column(_sql.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = _orm.relationship("User")
    restaurant = _orm.relationship("Restaurant", back_populates="reviews")


### MENU ET DISH ###
class Menu(Base):
    __tablename__ = "menus"

    id = _sql.Column(_sql.Integer, primary_key=True)
    name = _sql.Column(_sql.String, nullable=False)
    description = _sql.Column(_sql.String)
    restaurant_id = _sql.Column(_sql.Integer, _sql.ForeignKey("restaurants.id"), nullable=False)

    restaurant = _orm.relationship("Restaurant", back_populates="menus")
    menu_dishes = _orm.relationship("MenuDish", back_populates="menu")





class Dish(Base):
    __tablename__ = "dishes"

    id = _sql.Column(_sql.Integer, primary_key=True)
    name = _sql.Column(_sql.String, nullable=False)
    description = _sql.Column(_sql.String)
    price = _sql.Column(_sql.Float, nullable=False)
    dish_image_url = _sql.Column(_sql.String)
    restaurant_id = _sql.Column(_sql.Integer, _sql.ForeignKey("restaurants.id"), nullable=False)
    category_id = _sql.Column(_sql.Integer, _sql.ForeignKey("dish_categories.id"))

    restaurant = _orm.relationship("Restaurant", back_populates="dishes")
    category = _orm.relationship("DishCategory", back_populates="dishes")
    supplements = _orm.relationship("Supplement", back_populates="dish")
    order_items = _orm.relationship("OrderItem", back_populates="dish")
    menu_dishes = _orm.relationship("MenuDish", back_populates="dish")
    reviews = _orm.relationship("Comment", back_populates="dish")


class MenuDish(Base):
    __tablename__ = "menu_dishes"

    id = _sql.Column(_sql.Integer, primary_key=True)
    menu_id = _sql.Column(_sql.Integer, _sql.ForeignKey("menus.id"))
    dish_id = _sql.Column(_sql.Integer, _sql.ForeignKey("dishes.id"))

    menu = _orm.relationship("Menu", back_populates="menu_dishes")
    dish = _orm.relationship("Dish", back_populates="menu_dishes")


class DishCategory(Base):
    __tablename__ = "dish_categories"

    id = _sql.Column(_sql.Integer, primary_key=True)
    name = _sql.Column(_sql.String, unique=True, nullable=False)

    dishes = _orm.relationship("Dish", back_populates="category")


class Supplement(Base):
    __tablename__ = "supplements"

    id = _sql.Column(_sql.Integer, primary_key=True)
    name = _sql.Column(_sql.String, nullable=False)
    price = _sql.Column(_sql.Float, nullable=False)
    dish_id = _sql.Column(_sql.Integer, _sql.ForeignKey("dishes.id"), nullable=False)

    dish = _orm.relationship("Dish", back_populates="supplements")


### ORDERS ###
class Order(Base):
    __tablename__ = "orders"
    id = _sql.Column(_sql.Integer, primary_key=True, index=True)
    customer_id = _sql.Column(_sql.Integer, _sql.ForeignKey("users.id"), nullable=True)
    paid = _sql.Column(_sql.Boolean, default=False)
    status = _sql.Column(_sql.String, default="pending")  # pending, paid, payment_failed, cancelled, delivered
    address = _sql.Column(_sql.String, nullable=False)
    phone = _sql.Column(_sql.String, nullable=False)
    email = _sql.Column(_sql.String, nullable=False)
    created = _sql.Column(_sql.DateTime, default=datetime.utcnow)
    updated = _sql.Column(_sql.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Nouveaux champs pour les paiements Stripe
    stripe_payment_intent_id = _sql.Column(_sql.String, nullable=True)
    paid_at = _sql.Column(_sql.DateTime, nullable=True)
    paid_amount = _sql.Column(_sql.Float, nullable=True)
    paid_currency = _sql.Column(_sql.String, default="eur")
    
    # Relations
    customer = _orm.relationship("User", back_populates="orders")
    items = _orm.relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    # Relations commentées temporairement pour éviter les erreurs
    # stripe_transactions = _orm.relationship("StripeTransaction", back_populates="order", cascade="all, delete-orphan")
    employee_activities = _orm.relationship("EmployeeOrderActivity", back_populates="order", cascade="all, delete-orphan")
    stripe_payments = _orm.relationship("StripePayment", back_populates="order")
    commissions = _orm.relationship("Commission", back_populates="order")


class OrderItem(Base):
    __tablename__ = "order_items"

    id = _sql.Column(_sql.Integer, primary_key=True)
    order_id = _sql.Column(_sql.Integer, _sql.ForeignKey("orders.id"))
    dish_id = _sql.Column(_sql.Integer, _sql.ForeignKey("dishes.id"))
    quantity = _sql.Column(_sql.Integer, default=1)
    unit_price = _sql.Column(_sql.Float, nullable=False)  # Prix unitaire du plat
    total_price = _sql.Column(_sql.Float, nullable=False)  # Prix total avec suppléments

    address = _sql.Column(_sql.String)
    phone = _sql.Column(_sql.String)
    email = _sql.Column(_sql.String)

    order = _orm.relationship("Order", back_populates="items")
    dish = _orm.relationship("Dish", back_populates="order_items")
    supplements = _orm.relationship("OrderItemSupplement", back_populates="order_item", cascade="all, delete-orphan")


class OrderItemSupplement(Base):
    __tablename__ = "order_item_supplements"

    id = _sql.Column(_sql.Integer, primary_key=True)
    order_item_id = _sql.Column(_sql.Integer, _sql.ForeignKey("order_items.id"), nullable=False)
    supplement_id = _sql.Column(_sql.Integer, _sql.ForeignKey("supplements.id"), nullable=False)
    quantity = _sql.Column(_sql.Integer, default=1)
    unit_price = _sql.Column(_sql.Float, nullable=False)  # Prix unitaire du supplément
    total_price = _sql.Column(_sql.Float, nullable=False)  # Prix total du supplément

    order_item = _orm.relationship("OrderItem", back_populates="supplements")
    supplement = _orm.relationship("Supplement")


class Payment(Base):
    __tablename__ = "payments"

    id = _sql.Column(_sql.Integer, primary_key=True)
    order_id = _sql.Column(_sql.Integer, _sql.ForeignKey("orders.id"), nullable=False)
    amount = _sql.Column(_sql.Float, nullable=False)
    status = _sql.Column(_sql.String, default="pending")
    paid_at = _sql.Column(_sql.DateTime)

    # order = _orm.relationship("Order", back_populates="payment")


### DIVERS ###
class Comment(Base):
    __tablename__ = "comments"

    id = _sql.Column(_sql.Integer, primary_key=True)
    user_id = _sql.Column(_sql.Integer, _sql.ForeignKey("users.id"), nullable=False)
    dish_id = _sql.Column(_sql.Integer, _sql.ForeignKey("dishes.id"), nullable=False)
    rating = _sql.Column(_sql.Integer, nullable=False)  # 1-5 stars
    content = _sql.Column(_sql.String)
    created_at = _sql.Column(_sql.DateTime, default=datetime.utcnow)
    updated_at = _sql.Column(_sql.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = _orm.relationship("User", back_populates="dish_reviews")
    dish = _orm.relationship("Dish", back_populates="reviews")


class Favoris(Base):
    __tablename__ = "favoris"

    id = _sql.Column(_sql.Integer, primary_key=True)
    user_id = _sql.Column(_sql.Integer, _sql.ForeignKey("users.id"), nullable=False)
    favorited_object_id = _sql.Column(_sql.Integer, nullable=False)
    favorited_object_type = _sql.Column(_sql.String, nullable=False)  # 'dish' or 'restaurant'

    user = _orm.relationship("User", back_populates="favorites")
    # restaurant = _orm.relationship("Restaurant", back_populates="favorites")


class Complaint(Base):
    __tablename__ = "complaints"

    id = _sql.Column(_sql.Integer, primary_key=True)
    user_id = _sql.Column(_sql.Integer, _sql.ForeignKey("users.id"), nullable=False)
    order_id = _sql.Column(_sql.Integer, _sql.ForeignKey("orders.id"), nullable=True)
    subject = _sql.Column(_sql.String(255), nullable=False)
    message = _sql.Column(_sql.Text, nullable=False)
    status = _sql.Column(_sql.Enum(ComplaintStatus), default=ComplaintStatus.pending)
    created_at = _sql.Column(_sql.DateTime, default=datetime.utcnow)
    resolved_at = _sql.Column(_sql.DateTime, nullable=True)

    user = _orm.relationship("User", back_populates="complaints")
    # order = _orm.relationship("Order", back_populates="complaints")
    # restaurant = _orm.relationship("Restaurant", back_populates="complaints")


### WALLET SYSTEM ###
class Wallet(Base):
    __tablename__ = "wallets"

    id = _sql.Column(_sql.Integer, primary_key=True)
    restaurant_id = _sql.Column(_sql.Integer, _sql.ForeignKey("restaurants.id"), unique=True, nullable=False)
    balance = _sql.Column(_sql.Float, default=0.0)
    stripe_account_id = _sql.Column(_sql.String, nullable=True)  # Pour les transferts Stripe
    created_at = _sql.Column(_sql.DateTime, default=datetime.utcnow)
    updated_at = _sql.Column(_sql.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # restaurant = _orm.relationship("Restaurant", back_populates="wallet")
    transactions = _orm.relationship("WalletTransaction", back_populates="wallet")


class WalletTransaction(Base):
    __tablename__ = "wallet_transactions"

    id = _sql.Column(_sql.Integer, primary_key=True)
    wallet_id = _sql.Column(_sql.Integer, _sql.ForeignKey("wallets.id"), nullable=False)
    order_id = _sql.Column(_sql.Integer, _sql.ForeignKey("orders.id"), nullable=True)
    amount = _sql.Column(_sql.Float, nullable=False)
    type = _sql.Column(_sql.String, nullable=False)  # 'credit', 'debit', 'withdrawal'
    description = _sql.Column(_sql.String, nullable=True)
    stripe_payment_intent_id = _sql.Column(_sql.String, nullable=True)
    created_at = _sql.Column(_sql.DateTime, default=datetime.utcnow)

    wallet = _orm.relationship("Wallet", back_populates="transactions")
    order = _orm.relationship("Order")


### COMMISSION SYSTEM ###
class Commission(Base):
    __tablename__ = "commissions"
    
    id = _sql.Column(_sql.Integer, primary_key=True, index=True)
    order_id = _sql.Column(_sql.Integer, _sql.ForeignKey("orders.id"), nullable=False)
    restaurant_id = _sql.Column(_sql.Integer, _sql.ForeignKey("restaurants.id"), nullable=False)
    stripe_payment_id = _sql.Column(_sql.Integer, _sql.ForeignKey("stripe_payments.id"), nullable=False)
    
    # Montants
    order_amount = _sql.Column(_sql.Float, nullable=False)  # Montant total de la commande
    commission_rate = _sql.Column(_sql.Float, default=0.15)  # Taux de commission (15% par défaut)
    commission_amount = _sql.Column(_sql.Float, nullable=False)  # Montant de la commission
    restaurant_amount = _sql.Column(_sql.Float, nullable=False)  # Montant versé au restaurant
    
    # Statut
    status = _sql.Column(_sql.String(50), default="pending")  # pending, processed, paid_out
    
    # Métadonnées
    processed_at = _sql.Column(_sql.DateTime, nullable=True)
    paid_out_at = _sql.Column(_sql.DateTime, nullable=True)
    created_at = _sql.Column(_sql.DateTime, default=datetime.utcnow)
    updated_at = _sql.Column(_sql.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    order = _orm.relationship("Order", back_populates="commissions")
    restaurant = _orm.relationship("Restaurant", back_populates="commissions")
    stripe_payment = _orm.relationship("StripePayment", back_populates="commissions")

### STRIPE PAYMENT SYSTEM ###
class StripePayment(Base):
    __tablename__ = "stripe_payments"
    
    id = _sql.Column(_sql.Integer, primary_key=True, index=True)
    payment_intent_id = _sql.Column(_sql.String, unique=True, index=True, nullable=False)
    order_id = _sql.Column(_sql.Integer, _sql.ForeignKey("orders.id"), nullable=True)
    user_id = _sql.Column(_sql.Integer, _sql.ForeignKey("users.id"), nullable=True)
    restaurant_id = _sql.Column(_sql.Integer, _sql.ForeignKey("restaurants.id"), nullable=True)
    
    amount = _sql.Column(_sql.Float, nullable=False)
    currency = _sql.Column(_sql.String(3), default="eur")
    status = _sql.Column(_sql.String(50), default="pending")
    payment_method = _sql.Column(_sql.String(50), nullable=True)
    
    # Métadonnées Stripe
    stripe_customer_id = _sql.Column(_sql.String, nullable=True)
    stripe_payment_method_id = _sql.Column(_sql.String, nullable=True)
    
    # Informations de livraison
    delivery_address = _sql.Column(_sql.String, nullable=True)
    delivery_instructions = _sql.Column(_sql.String, nullable=True)
    
    # Frais et commission
    application_fee = _sql.Column(_sql.Float, default=0)
    restaurant_amount = _sql.Column(_sql.Float, nullable=False)
    
    created_at = _sql.Column(_sql.DateTime, default=datetime.utcnow)
    updated_at = _sql.Column(_sql.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    order = _orm.relationship("Order", back_populates="stripe_payments")
    user = _orm.relationship("User", back_populates="stripe_payments")
    restaurant = _orm.relationship("Restaurant", back_populates="stripe_payments")
    commissions = _orm.relationship("Commission", back_populates="stripe_payment")

### STRIPE CONNECT ###
class StripeConnectAccount(Base):
    __tablename__ = "stripe_connect_accounts"

    id = _sql.Column(_sql.Integer, primary_key=True)
    restaurant_id = _sql.Column(_sql.Integer, _sql.ForeignKey("restaurants.id"), unique=True, nullable=False)
    stripe_account_id = _sql.Column(_sql.String, nullable=True)  # acct_... (optionnel maintenant)
    account_type = _sql.Column(_sql.String, default="express")  # standard, express, custom
    status = _sql.Column(_sql.String, default="pending")  # pending, active, restricted, disabled
    charges_enabled = _sql.Column(_sql.Boolean, default=False)
    payouts_enabled = _sql.Column(_sql.Boolean, default=False)
    details_submitted = _sql.Column(_sql.Boolean, default=False)
    
    # Nouvelles méthodes de paiement
    payment_method = _sql.Column(_sql.String, default="stripe")  # stripe, paypal, bank
    paypal_email = _sql.Column(_sql.String, nullable=True)  # Email PayPal du restaurateur
    bank_account = _sql.Column(_sql.JSON, nullable=True)  # Détails compte bancaire
    is_active = _sql.Column(_sql.Boolean, default=True)  # Méthode de paiement active
    
    created_at = _sql.Column(_sql.DateTime, default=datetime.utcnow)
    updated_at = _sql.Column(_sql.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    restaurant = _orm.relationship("Restaurant", back_populates="stripe_connect_account")


class BankAccount(Base):
    __tablename__ = "bank_accounts"

    id = _sql.Column(_sql.Integer, primary_key=True)
    restaurant_id = _sql.Column(_sql.Integer, _sql.ForeignKey("restaurants.id"), unique=True, nullable=False)
    account_holder = _sql.Column(_sql.String, nullable=False)  # Nom du titulaire
    account_number = _sql.Column(_sql.String, nullable=False)  # Numéro de compte
    bank_name = _sql.Column(_sql.String, nullable=False)  # Nom de la banque
    iban = _sql.Column(_sql.String, nullable=True)  # IBAN
    swift_code = _sql.Column(_sql.String, nullable=True)  # Code SWIFT/BIC
    is_verified = _sql.Column(_sql.Boolean, default=False)  # Compte vérifié
    created_at = _sql.Column(_sql.DateTime, default=datetime.utcnow)
    updated_at = _sql.Column(_sql.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # restaurant = _orm.relationship("Restaurant", back_populates="bank_account")


class StripeConnectTransfer(Base):
    __tablename__ = "stripe_connect_transfers"
    id = _sql.Column(_sql.Integer, primary_key=True, index=True)
    restaurant_id = _sql.Column(_sql.Integer, _sql.ForeignKey("restaurants.id"), nullable=False)
    stripe_transfer_id = _sql.Column(_sql.String, nullable=False)
    amount = _sql.Column(_sql.Float, nullable=False)
    currency = _sql.Column(_sql.String, default="eur")
    status = _sql.Column(_sql.String, nullable=False)  # pending, succeeded, failed
    transfer_type = _sql.Column(_sql.String, nullable=False)  # balance_to_connect, payout
    description = _sql.Column(_sql.String, nullable=True)
    created_at = _sql.Column(_sql.DateTime, default=datetime.utcnow)
    
    # Relations
    restaurant = _orm.relationship("Restaurant", back_populates="stripe_transfers")


class StripeConnectPayout(Base):
    __tablename__ = "stripe_connect_payouts"
    id = _sql.Column(_sql.Integer, primary_key=True, index=True)
    restaurant_id = _sql.Column(_sql.Integer, _sql.ForeignKey("restaurants.id"), nullable=False)
    stripe_payout_id = _sql.Column(_sql.String, nullable=False)
    amount = _sql.Column(_sql.Float, nullable=False)
    currency = _sql.Column(_sql.String, default="eur")
    status = _sql.Column(_sql.String, nullable=False)  # pending, succeeded, failed
    bank_account = _sql.Column(_sql.String, nullable=True)
    arrival_date = _sql.Column(_sql.DateTime, nullable=True)
    created_at = _sql.Column(_sql.DateTime, default=datetime.utcnow)
    
    # Relations
    restaurant = _orm.relationship("Restaurant", back_populates="stripe_payouts")


### EMPLOYEE SYSTEM ###
class EmployeeRole(Enum):
    MANAGER = "manager"           # Gestionnaire complet
    KITCHEN = "kitchen"           # Cuisine - plats et commandes
    SERVICE = "service"           # Service - commandes et clients
    CASHIER = "cashier"           # Caisse - commandes et paiements
    DELIVERY = "delivery"         # Livraison - commandes
    STAFF = "staff"               # Personnel général

class Employee(Base):
    __tablename__ = "employees"

    id = _sql.Column(_sql.Integer, primary_key=True)
    restaurant_id = _sql.Column(_sql.Integer, _sql.ForeignKey("restaurants.id"), nullable=False)
    email = _sql.Column(_sql.String, unique=True, nullable=False)
    hashed_password = _sql.Column(_sql.String, nullable=False)
    first_name = _sql.Column(_sql.String, nullable=False)
    last_name = _sql.Column(_sql.String, nullable=False)
    phone = _sql.Column(_sql.String, nullable=True)
    role = _sql.Column(_sql.Enum(EmployeeRole), nullable=False)
    is_active = _sql.Column(_sql.Boolean, default=True)
    hire_date = _sql.Column(_sql.Date, nullable=False)
    salary = _sql.Column(_sql.Float, nullable=True)
    permissions = _sql.Column(_sql.JSON, default=dict)  # Permissions spécifiques
    created_at = _sql.Column(_sql.DateTime, default=datetime.utcnow)
    updated_at = _sql.Column(_sql.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = _sql.Column(_sql.DateTime, nullable=True)

    # Relations
    # restaurant = _orm.relationship("Restaurant", back_populates="employees")
    order_activities = _orm.relationship("EmployeeOrderActivity", back_populates="employee")

    def verify_password(self, password: str):
        return _hash.bcrypt.verify(password, self.hashed_password)

    def has_permission(self, permission: str) -> bool:
        """Vérifie si l'employé a une permission spécifique"""
        if not self.is_active:
            return False
        
        # Permissions par rôle
        role_permissions = {
            EmployeeRole.MANAGER: [
                "dashboard_view", "dashboard_edit",
                "orders_view", "orders_edit", "orders_delete",
                "dishes_view", "dishes_edit", "dishes_delete", "dishes_create",
                "menus_view", "menus_edit", "menus_delete", "menus_create",
                "employees_view", "employees_edit", "employees_delete", "employees_create",
                "reviews_view", "reviews_edit", "reviews_delete",
                "analytics_view", "analytics_edit",
                "settings_view", "settings_edit"
            ],
            EmployeeRole.KITCHEN: [
                "dashboard_view",
                "orders_view", "orders_edit",
                "dishes_view", "dishes_edit",
                "menus_view"
            ],
            EmployeeRole.SERVICE: [
                "dashboard_view",
                "orders_view", "orders_edit",
                "dishes_view",
                "menus_view"
            ],
            EmployeeRole.CASHIER: [
                "dashboard_view",
                "orders_view", "orders_edit",
                "dishes_view",
                "menus_view"
            ],
            EmployeeRole.DELIVERY: [
                "dashboard_view",
                "orders_view", "orders_edit"
            ],
            EmployeeRole.STAFF: [
                "dashboard_view",
                "orders_view"
            ]
        }
        
        # Vérifier les permissions du rôle
        if permission in role_permissions.get(self.role, []):
            return True
        
        # Vérifier les permissions personnalisées
        return self.permissions.get(permission, False)

    def get_display_name(self) -> str:
        """Retourne le nom complet de l'employé"""
        return f"{self.first_name} {self.last_name}"

    def get_role_display_name(self) -> str:
        """Retourne le nom d'affichage du rôle"""
        role_names = {
            EmployeeRole.MANAGER: "Gestionnaire",
            EmployeeRole.KITCHEN: "Cuisine",
            EmployeeRole.SERVICE: "Service",
            EmployeeRole.CASHIER: "Caisse",
            EmployeeRole.DELIVERY: "Livraison",
            EmployeeRole.STAFF: "Personnel"
        }
        return role_names.get(self.role, self.role.value)


class EmployeeOrderActivity(Base):
    __tablename__ = "employee_order_activities"

    id = _sql.Column(_sql.Integer, primary_key=True)
    employee_id = _sql.Column(_sql.Integer, _sql.ForeignKey("employees.id"), nullable=False)
    order_id = _sql.Column(_sql.Integer, _sql.ForeignKey("orders.id"), nullable=False)
    action = _sql.Column(_sql.String, nullable=False)  # 'created', 'updated', 'status_changed', 'cancelled'
    details = _sql.Column(_sql.JSON, nullable=True)  # Détails de l'action
    created_at = _sql.Column(_sql.DateTime, default=datetime.utcnow)

    employee = _orm.relationship("Employee", back_populates="order_activities")
    order = _orm.relationship("Order", back_populates="employee_activities")


# -----------------------------
# CATERING SERVICE MODELS
# -----------------------------

class CateringService(Base):
    __tablename__ = "catering_services"

    id = _sql.Column(_sql.Integer, primary_key=True, index=True)
    restaurant_id = _sql.Column(_sql.Integer, _sql.ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False)
    name = _sql.Column(_sql.String(255), nullable=False)
    description = _sql.Column(_sql.Text, nullable=True)
    price_per_person = _sql.Column(_sql.Numeric(10, 2), nullable=False)
    minimum_guests = _sql.Column(_sql.Integer, nullable=False, default=10)
    maximum_guests = _sql.Column(_sql.Integer, nullable=False, default=100)
    preparation_time = _sql.Column(_sql.String(50), nullable=False, default="24h")
    delivery_radius = _sql.Column(_sql.Integer, nullable=False, default=30)  # en km
    is_active = _sql.Column(_sql.Boolean, nullable=False, default=True)
    image_url = _sql.Column(_sql.String(500), nullable=True)
    created_at = _sql.Column(_sql.DateTime(timezone=True), server_default=func.now())
    updated_at = _sql.Column(_sql.DateTime(timezone=True), onupdate=func.now())

    # Relations
    restaurant = _orm.relationship("Restaurant", back_populates="catering_services")
    menus = _orm.relationship("CateringMenu", back_populates="service", cascade="all, delete")
    requests = _orm.relationship("CateringRequest", back_populates="service", cascade="all, delete")


class CateringRequest(Base):
    __tablename__ = "catering_requests"

    id = _sql.Column(_sql.Integer, primary_key=True, index=True)
    service_id = _sql.Column(_sql.Integer, _sql.ForeignKey("catering_services.id", ondelete="CASCADE"), nullable=False)
    client_name = _sql.Column(_sql.String(255), nullable=False)
    client_email = _sql.Column(_sql.String(255), nullable=False)
    client_phone = _sql.Column(_sql.String(50), nullable=True)
    event_type = _sql.Column(_sql.String(100), nullable=False)
    event_date = _sql.Column(_sql.DateTime(timezone=True), nullable=False)
    guest_count = _sql.Column(_sql.Integer, nullable=False)
    location = _sql.Column(_sql.Text, nullable=False)
    special_requirements = _sql.Column(_sql.Text, nullable=True)
    total_price = _sql.Column(_sql.Numeric(10, 2), nullable=False)
    status = _sql.Column(_sql.String(50), nullable=False, default="pending")  # pending, confirmed, completed, cancelled
    payment_status = _sql.Column(_sql.String(50), nullable=False, default="pending")  # pending, paid, refunded
    created_at = _sql.Column(_sql.DateTime(timezone=True), server_default=func.now())
    updated_at = _sql.Column(_sql.DateTime(timezone=True), onupdate=func.now())

    # Relations
    service = _orm.relationship("CateringService", back_populates="requests")
    reviews = _orm.relationship("CateringReview", back_populates="request", cascade="all, delete")


class CateringMenu(Base):
    __tablename__ = "catering_menus"

    id = _sql.Column(_sql.Integer, primary_key=True, index=True)
    service_id = _sql.Column(_sql.Integer, _sql.ForeignKey("catering_services.id", ondelete="CASCADE"), nullable=False)
    name = _sql.Column(_sql.String(255), nullable=False)
    description = _sql.Column(_sql.Text, nullable=True)
    price_per_person = _sql.Column(_sql.Numeric(10, 2), nullable=False)
    is_active = _sql.Column(_sql.Boolean, nullable=False, default=True)
    created_at = _sql.Column(_sql.DateTime(timezone=True), server_default=func.now())

    # Relations
    service = _orm.relationship("CateringService", back_populates="menus")
    items = _orm.relationship("CateringMenuItem", back_populates="menu", cascade="all, delete")


class CateringMenuItem(Base):
    __tablename__ = "catering_menu_items"

    id = _sql.Column(_sql.Integer, primary_key=True, index=True)
    menu_id = _sql.Column(_sql.Integer, _sql.ForeignKey("catering_menus.id", ondelete="CASCADE"), nullable=False)
    dish_name = _sql.Column(_sql.String(255), nullable=False)
    description = _sql.Column(_sql.Text, nullable=True)
    category = _sql.Column(_sql.String(100), nullable=False)  # entrée, plat, dessert, boisson
    allergens = _sql.Column(_sql.JSON, nullable=True)  # tableau des allergènes
    is_vegetarian = _sql.Column(_sql.Boolean, default=False)
    is_vegan = _sql.Column(_sql.Boolean, default=False)
    is_gluten_free = _sql.Column(_sql.Boolean, default=False)
    created_at = _sql.Column(_sql.DateTime(timezone=True), server_default=func.now())

    # Relations
    menu = _orm.relationship("CateringMenu", back_populates="items")


class CateringReview(Base):
    __tablename__ = "catering_reviews"

    id = _sql.Column(_sql.Integer, primary_key=True, index=True)
    request_id = _sql.Column(_sql.Integer, _sql.ForeignKey("catering_requests.id", ondelete="CASCADE"), nullable=False)
    rating = _sql.Column(_sql.Integer, nullable=False)  # 1-5 étoiles
    comment = _sql.Column(_sql.Text, nullable=True)
    created_at = _sql.Column(_sql.DateTime(timezone=True), server_default=func.now())

    # Relations
    request = _orm.relationship("CateringRequest", back_populates="reviews")




