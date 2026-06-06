from database import engine
from sqlalchemy import text

try:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print("✅ Connexion MySQL OK :", result.scalar())
except Exception as e:
    print("❌ Échec de connexion :", e)