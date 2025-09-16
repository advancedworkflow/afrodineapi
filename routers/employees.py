from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from structure.schemas import (
    EmployeeCreate, EmployeeRead, EmployeeUpdate, EmployeeLogin, 
    EmployeeToken, EmployeePermissionUpdate, EmployeeDashboardStats,
    EmployeeOrderActivityCreate, EmployeeOrderActivityRead
)
from structure.models import Employee, EmployeeRole
from employee_services import (
    create_employee, get_employee_by_email, get_employee_by_id,
    get_employees_by_restaurant, update_employee, delete_employee,
    authenticate_employee, create_employee_token, get_employee_dashboard_stats,
    create_employee_activity, update_employee_permissions,
    deactivate_employee, activate_employee
)
from main_services import get_database
from utils import get_current_restaurant

router = APIRouter(
    prefix="/employees",
    tags=["Employees"]
)

@router.post("/login", response_model=EmployeeToken)
def employee_login(
    employee_credentials: EmployeeLogin,
    db: Session = Depends(get_database)
):
    """Connexion d'un employé"""
    employee = authenticate_employee(db, employee_credentials.email, employee_credentials.password)
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect"
        )
    
    return create_employee_token(employee)

@router.post("/", response_model=EmployeeRead, status_code=status.HTTP_201_CREATED)
def create_employee_route(
    employee_data: EmployeeCreate,
    db: Session = Depends(get_database),
    current_restaurant = Depends(get_current_restaurant)
):
    """Créer un nouvel employé (seulement pour le restaurant connecté)"""
    # Vérifier que l'employé appartient au restaurant connecté
    if employee_data.restaurant_id != current_restaurant.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Vous ne pouvez créer des employés que pour votre restaurant"
        )
    
    return create_employee(db, employee_data)

@router.get("/", response_model=List[EmployeeRead])
def get_employees(
    db: Session = Depends(get_database),
    current_restaurant = Depends(get_current_restaurant)
):
    """Récupérer tous les employés du restaurant connecté"""
    return get_employees_by_restaurant(db, current_restaurant.id)

@router.get("/{employee_id}", response_model=EmployeeRead)
def get_employee(
    employee_id: int,
    db: Session = Depends(get_database),
    current_restaurant = Depends(get_current_restaurant)
):
    """Récupérer un employé spécifique"""
    employee = get_employee_by_id(db, employee_id)
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employé non trouvé"
        )
    
    # Vérifier que l'employé appartient au restaurant connecté
    if employee.restaurant_id != current_restaurant.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès refusé"
        )
    
    return employee

@router.put("/{employee_id}", response_model=EmployeeRead)
def update_employee_route(
    employee_id: int,
    employee_data: EmployeeUpdate,
    db: Session = Depends(get_database),
    current_restaurant = Depends(get_current_restaurant)
):
    """Mettre à jour un employé"""
    employee = get_employee_by_id(db, employee_id)
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employé non trouvé"
        )
    
    # Vérifier que l'employé appartient au restaurant connecté
    if employee.restaurant_id != current_restaurant.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès refusé"
        )
    
    return update_employee(db, employee_id, employee_data)

@router.delete("/{employee_id}")
def delete_employee_route(
    employee_id: int,
    db: Session = Depends(get_database),
    current_restaurant = Depends(get_current_restaurant)
):
    """Supprimer un employé"""
    employee = get_employee_by_id(db, employee_id)
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employé non trouvé"
        )
    
    # Vérifier que l'employé appartient au restaurant connecté
    if employee.restaurant_id != current_restaurant.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès refusé"
        )
    
    delete_employee(db, employee_id)
    return {"message": "Employé supprimé avec succès"}

@router.get("/dashboard/stats", response_model=EmployeeDashboardStats)
def get_employee_dashboard_stats_route(
    db: Session = Depends(get_database),
    current_restaurant = Depends(get_current_restaurant)
):
    """Obtenir les statistiques du dashboard des employés"""
    return get_employee_dashboard_stats(db, current_restaurant.id)

@router.put("/{employee_id}/permissions", response_model=EmployeeRead)
def update_employee_permissions_route(
    employee_id: int,
    permissions_data: EmployeePermissionUpdate,
    db: Session = Depends(get_database),
    current_restaurant = Depends(get_current_restaurant)
):
    """Mettre à jour les permissions d'un employé"""
    employee = get_employee_by_id(db, employee_id)
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employé non trouvé"
        )
    
    # Vérifier que l'employé appartient au restaurant connecté
    if employee.restaurant_id != current_restaurant.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès refusé"
        )
    
    return update_employee_permissions(db, employee_id, permissions_data.permissions)

@router.put("/{employee_id}/deactivate", response_model=EmployeeRead)
def deactivate_employee_route(
    employee_id: int,
    db: Session = Depends(get_database),
    current_restaurant = Depends(get_current_restaurant)
):
    """Désactiver un employé"""
    employee = get_employee_by_id(db, employee_id)
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employé non trouvé"
        )
    
    # Vérifier que l'employé appartient au restaurant connecté
    if employee.restaurant_id != current_restaurant.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès refusé"
        )
    
    return deactivate_employee(db, employee_id)

@router.put("/{employee_id}/activate", response_model=EmployeeRead)
def activate_employee_route(
    employee_id: int,
    db: Session = Depends(get_database),
    current_restaurant = Depends(get_current_restaurant)
):
    """Réactiver un employé"""
    employee = get_employee_by_id(db, employee_id)
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employé non trouvé"
        )
    
    # Vérifier que l'employé appartient au restaurant connecté
    if employee.restaurant_id != current_restaurant.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès refusé"
        )
    
    return activate_employee(db, employee_id)

@router.get("/roles", response_model=List[dict])
def get_employee_roles():
    """Obtenir la liste des rôles disponibles"""
    roles = []
    for role in EmployeeRole:
        roles.append({
            "value": role.value,
            "display_name": role.value.replace("_", " ").title(),
            "description": get_role_description(role)
        })
    return roles

def get_role_description(role: EmployeeRole) -> str:
    """Obtenir la description d'un rôle"""
    descriptions = {
        EmployeeRole.MANAGER: "Accès complet au dashboard et à toutes les fonctionnalités",
        EmployeeRole.KITCHEN: "Gestion des plats et des commandes en cuisine",
        EmployeeRole.SERVICE: "Gestion du service client et des commandes",
        EmployeeRole.CASHIER: "Gestion des paiements et de la caisse",
        EmployeeRole.DELIVERY: "Gestion des livraisons et des commandes",
        EmployeeRole.STAFF: "Accès limité aux fonctionnalités de base"
    }
    return descriptions.get(role, "Rôle personnalisé") 