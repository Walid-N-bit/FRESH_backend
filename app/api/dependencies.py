from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from app.api.models import User
import jwt
from app.config import SECRET_KEY, JWT_ALGO, _401_HEADER
from app.db.database import SessionFactory
from app.db.models import DbUser
from sqlalchemy import select

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def get_user(username: str) -> User | None:
    with SessionFactory() as session:
        user = session.scalar(select(DbUser).where(DbUser.username == username))
        if user is None:
            return None
        pyd_user = User.model_validate(user)
    return pyd_user


def generate_jwt(payload: dict, secret_key: str):
    return jwt.encode(payload, secret_key, algorithm=JWT_ALGO)


def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    # decode jwt
    unauth_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers=_401_HEADER,
    )
    try:
        user_data = jwt.decode(token, SECRET_KEY, [JWT_ALGO])
    except jwt.exceptions.InvalidTokenError:
        raise unauth_exc

    subject = user_data.get("sub")
    user = get_user(subject)
    if user is None:
        raise unauth_exc

    return user


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    if current_user.disabled:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Account disabled"
        )
    return current_user
