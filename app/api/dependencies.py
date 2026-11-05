from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from api.models import User
import jwt
from api.config import SECRET_KEY, JWT_ALGO, _401_HEADER

USERS_DB = {
    "genghiskhan": {
        "username": "genghiskhan",
        "email": "genghiskhan@mongolia.com",
        "hashed_pwd": "$argon2id$v=19$m=65536,t=3,p=4$0cObnvhzqRAmnBzASKlC3Q$eZXzGNHqKc2DZHu3GHTPRW6WhSx+IXrStQiBnvmXvl8",
    },
    "juliuscaesar": {
        "username": "juliuscaesar",
        "email": "juliuscaesar@roma.com",
        "hashed_pwd": "$argon2id$v=19$m=65536,t=3,p=4$ar9y+bG9NfJhILdPDbdrpg$oKJEWk/6F1RYC/MJSkFwiR1LLHyVz0TjSdXxJSscHSA",
    },
    "napoleonbonaparte": {
        "username": "napoleonbonaparte",
        "email": "napoleonbonaparte@france.com",
        "hashed_pwd": "$argon2id$v=19$m=65536,t=3,p=4$owOb5JI35m9Rmg9RwMfHRw$WbEfIi2X2QFF2RV/bmf0UsUofZ/m5f1av5zgJLXF85I",
        "disabled": True,
    },
}

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def get_user(username: str) -> User | None:
    user = USERS_DB.get(username)
    if user is None:
        return None
    return User(**user)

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
