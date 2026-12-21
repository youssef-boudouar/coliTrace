import bcrypt
import jwt
from datetime import datetime, timedelta, timezone
import os
from dotenv import load_dotenv


from app.core.config import settings

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")

def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def create_access_token(utilisateur_id: int, role: str) -> str :
    current_time = datetime.now(timezone.utc)
    payload = {
        "sub" : str(utilisateur_id),
        "role" : role,
        "iat" : current_time,
        "exp" : current_time + timedelta(minutes=settings.jwt_expire_minutes)
    }
    token = jwt.encode(payload, settings.jwt_secret_key,algorithm="HS256")
    return token

def decode_access_token(token: str) -> dict:
    payload = jwt.decode(
        token,
        key=settings.jwt_secret_key,                       
        algorithms=["HS256"],            
        options={"require": ["sub", "exp"]},   
    )
    return payload