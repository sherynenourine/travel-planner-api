import os

import requests
import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

import models
import schemas
from database import Base, engine, get_db
from auth import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

# ---------------------------------------------------------------------------
# Ce fichier importe 4 fonctions depuis auth.py :
#   - hash_password(password) -> str
#   - verify_password(password, hashed) -> bool
#   - create_access_token(subject) -> str
#   - decode_access_token(token) -> dict
# Si tes fonctions portent d'autres noms dans auth.py, adapte les imports.
# ---------------------------------------------------------------------------

# Cree la table users au demarrage si elle n'existe pas encore
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Travel Planner", version="1.0.0")

# Bouton "Authorize" de Swagger : on y colle le token renvoye par /login
bearer_scheme = HTTPBearer()


# ===========================================================================
# Service meteo (OpenWeatherMap) + activites
# ===========================================================================
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"

ACTIVITIES = {
    "paris": ["Visiter le Louvre", "Monter a la tour Eiffel", "Croisiere sur la Seine"],
    "london": ["Voir Big Ben", "Visiter le British Museum", "Tour en London Eye"],
    "tokyo": ["Temple Senso-ji", "Quartier de Shibuya", "TeamLab Planets"],
}
DEFAULT_ACTIVITIES = [
    "Visiter le centre-ville historique",
    "Decouvrir un musee local",
    "Gouter la cuisine regionale",
]


def get_weather(city: str) -> dict:
    if not OPENWEATHER_API_KEY:
        raise HTTPException(
            status_code=500, detail="Cle API meteo manquante (OPENWEATHER_API_KEY)."
        )

    params = {
        "q": city,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric",  # degres Celsius
        "lang": "fr",       # description en francais
    }

    try:
        resp = requests.get(OPENWEATHER_URL, params=params, timeout=10)
    except requests.RequestException:
        raise HTTPException(status_code=502, detail="Service meteo injoignable.")

    if resp.status_code == 404:
        raise HTTPException(status_code=404, detail=f"Ville introuvable : {city}.")
    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail="Erreur du service meteo.")

    data = resp.json()
    return {
        "temperature": data["main"]["temp"],
        "description": data["weather"][0]["description"],
    }


def get_activities(city: str) -> list[str]:
    return ACTIVITIES.get(city.lower(), DEFAULT_ACTIVITIES)


# ===========================================================================
# Dependance : recupere l'utilisateur courant a partir du token JWT
# ===========================================================================
def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    cred_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token invalide ou expire.",
    )
    try:
        payload = decode_access_token(creds.credentials)
        email = payload.get("sub")
        if email is None:
            raise cred_exc
    except jwt.PyJWTError:
        raise cred_exc

    user = db.query(models.User).filter(models.User.email == email).first()
    if user is None:
        raise cred_exc
    return user


# ===========================================================================
# 1. Inscription
# ===========================================================================
@app.post("/users", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Cet e-mail est deja utilise.")

    new_user = models.User(
        email=user.email,
        hashed_password=hash_password(user.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user  # renvoie id + email


# ===========================================================================
# 2. Connexion
# ===========================================================================
@app.post("/login", response_model=schemas.Token)
def login(credentials: schemas.UserCreate, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == credentials.email).first()
    if user is None or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Identifiants invalides.")

    token = create_access_token(subject=user.email)
    return {"access_token": token, "token_type": "bearer"}


# ===========================================================================
# 3. Planification (route protegee par JWT)
# ===========================================================================
@app.post("/plan", response_model=schemas.PlanResponse)
def plan(
    req: schemas.PlanRequest,
    current_user: models.User = Depends(get_current_user),
):
    weather = get_weather(req.city)
    activities = get_activities(req.city)
    return {
        "city": req.city,
        "weather": weather,
        "activities": activities,
    }
