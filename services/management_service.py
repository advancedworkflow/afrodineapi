"""
Service de management pour les pages de gestion des restaurants
Gère toutes les opérations CRUD et les métriques
"""

from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc
from decimal import Decimal

from structure.models import (
    Restaurant, Dish, Order, OrderItem, User, Employee, 
    Review, Comment, Wallet, WalletTransaction, Commission,
    StripePayment, Menu, MenuDish, DishCategory, Supplement,
    RestaurantHours, EmployeeOrderActivity
)

class ManagementService:
    """Service principal pour la gestion des restaurants"""
    
    def __init__(self, db: Session):
        self.db = db
    
    # ==================== DASHBOARD ====================
    
    def get_dashboard_stats(self, restaurant_id: int) -> Dict[str, Any]:
        """Récupère les statistiques du dashboard"""
        try:
            # Statistiques des commandes
            total_orders = self.db.query(Order).filter(
                Order.items.any(OrderItem.dish.has(Dish.restaurant_id == restaurant_id))
            ).count()
            
            # Commandes du jour
            today = datetime.utcnow().date()
            orders_today = self.db.query(Order).filter(
                and_(
                    Order.items.any(OrderItem.dish.has(Dish.restaurant_id == restaurant_id)),
                    func.date(Order.created) == today
                )
            ).count()
            
            # Revenus totaux
            total_revenue = self.db.query(func.sum(OrderItem.total_price)).filter(
                OrderItem.dish.has(Dish.restaurant_id == restaurant_id)
            ).scalar() or 0.0
            
            # Revenus du jour
            revenue_today = self.db.query(func.sum(OrderItem.total_price)).filter(
                and_(
                    OrderItem.dish.has(Dish.restaurant_id == restaurant_id),
                    func.date(OrderItem.order.has(Order.created)) == today
                )
            ).scalar() or 0.0
            
            # Nombre de plats
            total_dishes = self.db.query(Dish).filter(
                Dish.restaurant_id == restaurant_id
            ).count()
            
            # Note moyenne
            avg_rating = self.db.query(func.avg(Review.rating)).filter(
                Review.restaurant_id == restaurant_id
            ).scalar() or 0.0
            
            return {
                'total_orders': total_orders,
                'orders_today': orders_today,
                'total_revenue': float(total_revenue),
                'revenue_today': float(revenue_today),
                'total_dishes': total_dishes,
                'avg_rating': round(float(avg_rating), 1),
                'last_updated': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération des stats: {str(e)}")
    
    # ==================== COMMANDES ====================
    
    def get_orders(self, restaurant_id: int, status: str = None, limit: int = 50) -> List[Dict[str, Any]]:
        """Récupère les commandes d'un restaurant"""
        try:
            query = self.db.query(Order).filter(
                Order.items.any(OrderItem.dish.has(Dish.restaurant_id == restaurant_id))
            )
            
            if status:
                query = query.filter(Order.status == status)
            
            orders = query.order_by(desc(Order.created)).limit(limit).all()
            
            result = []
            for order in orders:
                # Calculer le total de la commande
                total = sum(item.total_price for item in order.items 
                          if item.dish.restaurant_id == restaurant_id)
                
                result.append({
                    'id': order.id,
                    'customer_name': f"{order.customer.client_profile.first_name} {order.customer.client_profile.last_name}" if order.customer and order.customer.client_profile else "Client inconnu",
                    'status': order.status,
                    'total': float(total),
                    'created': order.created.isoformat(),
                    'address': order.address,
                    'phone': order.phone,
                    'items_count': len([item for item in order.items if item.dish.restaurant_id == restaurant_id])
                })
            
            return result
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération des commandes: {str(e)}")
    
    def update_order_status(self, order_id: int, new_status: str) -> bool:
        """Met à jour le statut d'une commande"""
        try:
            order = self.db.query(Order).filter(Order.id == order_id).first()
            if order:
                order.status = new_status
                order.updated = datetime.utcnow()
                self.db.commit()
                return True
            return False
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la mise à jour: {str(e)}")
    
    # ==================== PLATS ====================
    
    def get_dishes(self, restaurant_id: int, category_id: int = None) -> List[Dict[str, Any]]:
        """Récupère les plats d'un restaurant"""
        try:
            query = self.db.query(Dish).filter(Dish.restaurant_id == restaurant_id)
            
            if category_id:
                query = query.filter(Dish.category_id == category_id)
            
            dishes = query.all()
            
            result = []
            for dish in dishes:
                # Compter les commandes pour ce plat
                order_count = self.db.query(OrderItem).filter(
                    OrderItem.dish_id == dish.id
                ).count()
                
                # Note moyenne
                avg_rating = self.db.query(func.avg(Comment.rating)).filter(
                    Comment.dish_id == dish.id
                ).scalar() or 0.0
                
                result.append({
                    'id': dish.id,
                    'name': dish.name,
                    'description': dish.description,
                    'price': float(dish.price),
                    'image_url': dish.dish_image_url,
                    'category': dish.category.name if dish.category else "Sans catégorie",
                    'order_count': order_count,
                    'avg_rating': round(float(avg_rating), 1),
                    'supplements_count': len(dish.supplements)
                })
            
            return result
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération des plats: {str(e)}")
    
    def create_dish(self, restaurant_id: int, dish_data: Dict[str, Any]) -> Dict[str, Any]:
        """Crée un nouveau plat"""
        try:
            dish = Dish(
                name=dish_data['name'],
                description=dish_data.get('description', ''),
                price=float(dish_data['price']),
                dish_image_url=dish_data.get('image_url', ''),
                restaurant_id=restaurant_id,
                category_id=dish_data.get('category_id')
            )
            
            self.db.add(dish)
            self.db.commit()
            self.db.refresh(dish)
            
            return {
                'id': dish.id,
                'name': dish.name,
                'price': float(dish.price),
                'message': 'Plat créé avec succès'
            }
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la création: {str(e)}")
    
    def update_dish(self, dish_id: int, dish_data: Dict[str, Any]) -> bool:
        """Met à jour un plat"""
        try:
            dish = self.db.query(Dish).filter(Dish.id == dish_id).first()
            if dish:
                for key, value in dish_data.items():
                    if hasattr(dish, key):
                        if key == 'price':
                            setattr(dish, key, float(value))
                        else:
                            setattr(dish, key, value)
                
                self.db.commit()
                return True
            return False
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la mise à jour: {str(e)}")
    
    def delete_dish(self, dish_id: int) -> bool:
        """Supprime un plat"""
        try:
            dish = self.db.query(Dish).filter(Dish.id == dish_id).first()
            if dish:
                self.db.delete(dish)
                self.db.commit()
                return True
            return False
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la suppression: {str(e)}")
    
    # ==================== EMPLOYÉS ====================
    
    def get_employees(self, restaurant_id: int) -> List[Dict[str, Any]]:
        """Récupère les employés d'un restaurant"""
        try:
            employees = self.db.query(Employee).filter(
                Employee.restaurant_id == restaurant_id
            ).all()
            
            result = []
            for emp in employees:
                # Compter les activités récentes
                recent_activities = self.db.query(EmployeeOrderActivity).filter(
                    EmployeeOrderActivity.employee_id == emp.id
                ).count()
                
                result.append({
                    'id': emp.id,
                    'first_name': emp.first_name,
                    'last_name': emp.last_name,
                    'email': emp.email,
                    'role': emp.role.value,
                    'is_active': emp.is_active,
                    'hire_date': emp.hire_date.isoformat(),
                    'salary': emp.salary,
                    'recent_activities': recent_activities,
                    'last_login': emp.last_login.isoformat() if emp.last_login else None
                })
            
            return result
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération des employés: {str(e)}")
    
    def create_employee(self, restaurant_id: int, employee_data: Dict[str, Any]) -> Dict[str, Any]:
        """Crée un nouvel employé"""
        try:
            # Hasher le mot de passe
            from passlib.hash import bcrypt
            hashed_password = bcrypt.hash(employee_data['password'])
            
            employee = Employee(
                restaurant_id=restaurant_id,
                email=employee_data['email'],
                hashed_password=hashed_password,
                first_name=employee_data['first_name'],
                last_name=employee_data['last_name'],
                phone=employee_data.get('phone'),
                role=employee_data['role'],
                hire_date=datetime.strptime(employee_data['hire_date'], '%Y-%m-%d').date(),
                salary=float(employee_data.get('salary', 0))
            )
            
            self.db.add(employee)
            self.db.commit()
            self.db.refresh(employee)
            
            return {
                'id': employee.id,
                'email': employee.email,
                'message': 'Employé créé avec succès'
            }
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la création: {str(e)}")
    
    # ==================== WALLET ====================
    
    def get_wallet_info(self, restaurant_id: int) -> Dict[str, Any]:
        """Récupère les informations du wallet"""
        try:
            wallet = self.db.query(Wallet).filter(
                Wallet.restaurant_id == restaurant_id
            ).first()
            
            if not wallet:
                return {
                    'balance': 0.0,
                    'transactions': [],
                    'message': 'Aucun wallet trouvé'
                }
            
            # Récupérer les transactions récentes
            transactions = self.db.query(WalletTransaction).filter(
                WalletTransaction.wallet_id == wallet.id
            ).order_by(desc(WalletTransaction.created_at)).limit(10).all()
            
            transaction_list = []
            for trans in transactions:
                transaction_list.append({
                    'id': trans.id,
                    'amount': float(trans.amount),
                    'type': trans.type,
                    'description': trans.description,
                    'created_at': trans.created_at.isoformat(),
                    'order_id': trans.order_id
                })
            
            return {
                'balance': float(wallet.balance),
                'transactions': transaction_list,
                'wallet_id': wallet.id
            }
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération du wallet: {str(e)}")
    
    # ==================== ANALYTICS ====================
    
    def get_revenue_analytics(self, restaurant_id: int, days: int = 30) -> Dict[str, Any]:
        """Récupère les analytics de revenus"""
        try:
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            
            # Revenus par jour
            daily_revenue = self.db.query(
                func.date(Order.created).label('date'),
                func.sum(OrderItem.total_price).label('revenue')
            ).filter(
                and_(
                    OrderItem.dish.has(Dish.restaurant_id == restaurant_id),
                    Order.created >= start_date,
                    Order.created <= end_date
                )
            ).group_by(func.date(Order.created)).all()
            
            # Top plats
            top_dishes = self.db.query(
                Dish.name,
                func.sum(OrderItem.quantity).label('total_orders')
            ).filter(
                OrderItem.dish.has(Dish.restaurant_id == restaurant_id)
            ).group_by(Dish.name).order_by(desc(func.sum(OrderItem.quantity))).limit(5).all()
            
            # Statistiques des commandes
            order_stats = self.db.query(
                func.count(Order.id).label('total_orders'),
                func.avg(OrderItem.total_price).label('avg_order_value')
            ).filter(
                OrderItem.dish.has(Dish.restaurant_id == restaurant_id),
                Order.created >= start_date
            ).first()
            
            return {
                'daily_revenue': [
                    {
                        'date': str(day.date),
                        'revenue': float(day.revenue)
                    } for day in daily_revenue
                ],
                'top_dishes': [
                    {
                        'name': dish.name,
                        'orders': int(dish.total_orders)
                    } for dish in top_dishes
                ],
                'total_orders': int(order_stats.total_orders) if order_stats.total_orders else 0,
                'avg_order_value': float(order_stats.avg_order_value) if order_stats.avg_order_value else 0.0
            }
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération des analytics: {str(e)}")
    
    # ==================== SETTINGS ====================
    
    def get_restaurant_settings(self, restaurant_id: int) -> Dict[str, Any]:
        """Récupère les paramètres du restaurant"""
        try:
            restaurant = self.db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
            
            if not restaurant:
                raise Exception("Restaurant non trouvé")
            
            # Horaires
            hours = self.db.query(RestaurantHours).filter(
                RestaurantHours.restaurant_id == restaurant_id
            ).all()
            
            hours_dict = {}
            for hour in hours:
                hours_dict[hour.day_of_week] = {
                    'open_time': hour.open_time,
                    'close_time': hour.close_time,
                    'is_closed': hour.is_closed
                }
            
            return {
                'basic_info': {
                    'name': restaurant.name,
                    'description': restaurant.description,
                    'address': restaurant.address,
                    'phone': restaurant.phone,
                    'email': restaurant.email,
                    'cuisine_type': restaurant.cuisine_type
                },
                'delivery_settings': {
                    'delivery_fee': float(restaurant.delivery_fee),
                    'minimum_order': float(restaurant.minimum_order),
                    'is_active': restaurant.is_active
                },
                'hours': hours_dict,
                'commission_rate': float(restaurant.commission_rate)
            }
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération des paramètres: {str(e)}")
    
    def update_restaurant_settings(self, restaurant_id: int, settings_data: Dict[str, Any]) -> bool:
        """Met à jour les paramètres du restaurant"""
        try:
            restaurant = self.db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
            
            if not restaurant:
                return False
            
            # Mettre à jour les informations de base
            if 'basic_info' in settings_data:
                basic = settings_data['basic_info']
                for key, value in basic.items():
                    if hasattr(restaurant, key):
                        setattr(restaurant, key, value)
            
            # Mettre à jour les paramètres de livraison
            if 'delivery_settings' in settings_data:
                delivery = settings_data['delivery_settings']
                if 'delivery_fee' in delivery:
                    restaurant.delivery_fee = float(delivery['delivery_fee'])
                if 'minimum_order' in delivery:
                    restaurant.minimum_order = float(delivery['minimum_order'])
                if 'is_active' in delivery:
                    restaurant.is_active = delivery['is_active']
            
            # Mettre à jour les horaires
            if 'hours' in settings_data:
                for day, hours in settings_data['hours'].items():
                    hour_record = self.db.query(RestaurantHours).filter(
                        and_(
                            RestaurantHours.restaurant_id == restaurant_id,
                            RestaurantHours.day_of_week == int(day)
                        )
                    ).first()
                    
                    if hour_record:
                        hour_record.open_time = hours.get('open_time')
                        hour_record.close_time = hours.get('close_time')
                        hour_record.is_closed = hours.get('is_closed', False)
                    else:
                        # Créer un nouvel enregistrement
                        new_hour = RestaurantHours(
                            restaurant_id=restaurant_id,
                            day_of_week=int(day),
                            open_time=hours.get('open_time'),
                            close_time=hours.get('close_time'),
                            is_closed=hours.get('is_closed', False)
                        )
                        self.db.add(new_hour)
            
            restaurant.updated_at = datetime.utcnow()
            self.db.commit()
            return True
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la mise à jour: {str(e)}")
