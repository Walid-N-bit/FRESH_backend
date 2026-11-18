from pwdlib import PasswordHash
from app.config import _401_HEADER

print(_401_HEADER)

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

pw_hasher = PasswordHash.recommended()

pwd1 = "whatisbestinlife69"
pwd2 = "thedieiscast420"
pwd2 = "thereisnothingwecando"

print(pw_hasher.hash("thereisnothingwecando"))
print(pw_hasher.hash(pwd2))
