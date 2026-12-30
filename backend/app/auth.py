from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from google.auth.transport import requests
from google.oauth2 import id_token
from .config import FIREBASE_PROJECT_ID
from .db import query

bearer = HTTPBearer(auto_error=False)


def verify_uid(cred: HTTPAuthorizationCredentials | None = Depends(bearer)) -> str:
    if cred is None:
        raise HTTPException(401, "Login required")
    if not FIREBASE_PROJECT_ID:
        raise HTTPException(503, "Login is not configured")
    try:
        claims = id_token.verify_firebase_token(
            cred.credentials, requests.Request(), audience=FIREBASE_PROJECT_ID
        )
        issuer = f"https://securetoken.google.com/{FIREBASE_PROJECT_ID}"
        if claims["iss"] != issuer or not claims["sub"]:
            raise ValueError("bad token")
    except Exception:
        raise HTTPException(401, "Invalid login")
    return claims["sub"]


def current_user(uid: str = Depends(verify_uid)) -> str:
    query("INSERT INTO users (id) VALUES (:u) ON CONFLICT DO NOTHING", u=uid)
    return uid
