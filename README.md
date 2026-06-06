# Travel Planner API

API HTTP qui fournit, en une seule réponse JSON, la **météo actuelle** d'une ville et **trois idées d'activités** sur place. L'accès est protégé par authentification : les utilisateurs créent un compte, se connectent, et reçoivent un token JWT qui autorise leurs requêtes.

Construite avec **FastAPI**, elle expose une documentation interactive **Swagger** générée automatiquement.

## Fonctionnalités

- **Inscription** d'un utilisateur avec mot de passe haché (bcrypt)
- **Connexion** délivrant un token JWT
- **Planification** d'un voyage : météo (via OpenWeatherMap) + 3 activités, en une seule réponse JSON
- Gestion d'erreurs claire pour les appels aux API externes

## Technologies

- **Python** / **FastAPI**
- **MySQL** (testé avec XAMPP) via SQLAlchemy + PyMySQL
- **bcrypt** pour le hachage des mots de passe
- **PyJWT** pour les tokens
- **OpenWeatherMap** pour la météo

## Prérequis

- Python 3.10+
- Un serveur MySQL en fonctionnement (par exemple via [XAMPP](https://www.apachefriends.org/))
- Une clé API gratuite [OpenWeatherMap](https://openweathermap.org/api)

## Installation

1. **Cloner le dépôt**

   ```bash
   git clone https://github.com/sherynenourine/travel-planner-api.git
   cd travel-planner-api
   ```

2. **Créer et activer un environnement virtuel**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate      # sur Windows : .venv\Scripts\activate
   ```

3. **Installer les dépendances**

   ```bash
   pip install -r requirements.txt
   ```

4. **Créer la base de données**

   Démarre MySQL, puis crée la base (par exemple via phpMyAdmin ou en SQL) :

   ```sql
   CREATE DATABASE travel_planner;
   ```

   La table `users` est créée automatiquement au premier démarrage de l'application.

## Configuration

Crée un fichier `.env` à la racine du projet, sur le modèle suivant :

```dotenv
# MySQL
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=
MYSQL_DATABASE=travel_planner

# JWT
JWT_SECRET=remplace_par_une_longue_chaine_secrete
JWT_EXPIRE_MINUTES=60

# OpenWeatherMap
OPENWEATHER_API_KEY=ta_cle_api
```

> Le fichier `.env` contient des informations sensibles : il est exclu du dépôt via `.gitignore` et ne doit jamais être publié.

## Lancement

```bash
uvicorn main:app --reload
```

L'API est alors disponible sur `http://127.0.0.1:8000`, et la documentation interactive sur :

```
http://127.0.0.1:8000/docs
```

## Routes

### POST `/users` — Inscription

Crée un compte. Renvoie l'identifiant et l'email (jamais le mot de passe).

Requête :

```json
{
  "email": "test@mail.com",
  "password": "azerty123"
}
```

Réponse (`201`) :

```json
{
  "id": 1,
  "email": "test@mail.com"
}
```

### POST `/login` — Connexion

Vérifie les identifiants et renvoie un token JWT.

Requête :

```json
{
  "email": "test@mail.com",
  "password": "azerty123"
}
```

Réponse (`200`) :

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### POST `/plan` — Planification (route protégée)

Nécessite le token dans l'en-tête `Authorization: Bearer <token>`. Sur Swagger, utilise le bouton **Authorize** pour le renseigner.

Requête :

```json
{
  "city": "Paris"
}
```

Réponse (`200`) :

```json
{
  "city": "Paris",
  "weather": {
    "temperature": 18.4,
    "description": "ciel dégagé"
  },
  "activities": [
    "Visiter le Louvre",
    "Monter à la tour Eiffel",
    "Croisière sur la Seine"
  ]
}
```

## Gestion des erreurs

| Cas | Code | Message |
|-----|------|---------|
| Email déjà utilisé (inscription) | 400 | Cet e-mail est déjà utilisé. |
| Identifiants invalides (connexion) | 401 | Identifiants invalides. |
| Token absent ou invalide | 401 | Token invalide ou expiré. |
| Ville introuvable | 404 | Ville introuvable. |
| Service météo injoignable | 502 | Service météo injoignable. |

## Structure du projet

```
travel-planner-api/
├── main.py          # Application FastAPI et routes
├── database.py      # Connexion MySQL et session
├── models.py        # Modèle SQLAlchemy (table users)
├── schemas.py       # Schémas Pydantic (validation entrées/sorties)
├── auth.py          # Hachage des mots de passe et tokens JWT
├── requirements.txt # Dépendances
└── .env             # Variables sensibles (non versionné)
```
