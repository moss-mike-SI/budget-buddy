"""Shared FastAPI dependencies."""

from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import RevokedToken, User
from app.security import decode_token

bearer_scheme = HTTPBearer(auto_error=False)

DbSession = Annotated[Session, Depends(get_db)]

_UNAUTHORIZED = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Your session is invalid or has expired. Please log in again.",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_token_payload(
    db: DbSession,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> dict:
    if credentials is None:
        raise _UNAUTHORIZED
    try:
        payload = decode_token(credentials.credentials)
    except jwt.PyJWTError as exc:
        raise _UNAUTHORIZED from exc
    if db.get(RevokedToken, payload.get("jti", "")) is not None:
        raise _UNAUTHORIZED
    return payload


def get_current_user(db: DbSession, payload: Annotated[dict, Depends(get_token_payload)]) -> User:
    user = db.get(User, int(payload["sub"]))
    if user is None:
        raise _UNAUTHORIZED
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
TokenPayload = Annotated[dict, Depends(get_token_payload)]
