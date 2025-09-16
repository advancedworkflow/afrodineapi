from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
import structure.models as models

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/login")
oauth2_restaurant_scheme = OAuth2PasswordBearer(tokenUrl="/restaurants/login")


def get_current_restaurant_user(
    token: str = Depends(oauth2_restaurant_scheme),
    db: Session = None
) -> models.User:
    """Obtenir l'utilisateur restaurant actuel"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Import local pour éviter l'importation circulaire
        import main_services as services
        import jwt as _jwt
        from main_services import SECRET_KEY, ALGORITHM
        
        # Décoder le token pour obtenir l'email
        payload = _jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
            
        # Chercher l'utilisateur par email et type restaurant
        user = db.query(models.User).filter(
            models.User.email == email,
            models.User.profile_type == "restaurant"
        ).first()
        
        if user is None:
            raise credentials_exception
        return user
    except Exception:
        raise credentials_exception