from pydantic import BaseModel, EmailStr


# ===========================================================================
# Utilisateurs
# ===========================================================================
class UserCreate(BaseModel):
    """Donnees envoyees par le client pour /users et /login."""
    email: EmailStr
    password: str


class UserOut(BaseModel):
    """Donnees renvoyees apres inscription (jamais le mot de passe)."""
    id: int
    email: EmailStr

    class Config:
        from_attributes = True  # permet de renvoyer directement un objet SQLAlchemy


# ===========================================================================
# Authentification
# ===========================================================================
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ===========================================================================
# Planification
# ===========================================================================
class PlanRequest(BaseModel):
    """Corps de la requete /plan."""
    city: str


class Weather(BaseModel):
    temperature: float
    description: str


class PlanResponse(BaseModel):
    """Reponse JSON finale : ville + meteo + 3 activites."""
    city: str
    weather: Weather
    activities: list[str]
