import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from dotenv import load_dotenv

load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET", "change-me")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))


# ===========================================================================
# Mots de passe (hachage bcrypt)
# ===========================================================================
def hash_password(password: str) -> str:
    """Hache un mot de passe en clair et renvoie la chaine a stocker en base."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    """Compare un mot de passe en clair au hash stocke en base."""
    return bcrypt.checkpw(password.encode(), hashed.encode())


# ===========================================================================
# Tokens JWT
# ===========================================================================
def create_access_token(subject: str) -> str:
    """Genere un token JWT contenant l'email de l'utilisateur (sub) et une expiration."""
    expire = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MINUTES)
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Decode et verifie un token JWT. Leve jwt.PyJWTError si invalide ou expire."""
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
