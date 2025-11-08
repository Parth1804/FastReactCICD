from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from fastapi.security import OAuth2PasswordBearer


SECRET_KEY = "p9N4s7Xq2Vb8Lz0Rr6Uy3Hf1Kj5Mw2TgQeZ0aYc7Bp4Sd9Lv8Xk3Nw1Qe3Jr6Vn"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str, credentials_exception):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        return username
    except JWTError:
        raise credentials_exception
    
def authenticate_user(db, username: str, password: str):
    from backend import crud
    user = crud.get_user(db, username)
    if not user:
        return False
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    if not pwd_context.verify(password, user.password):
        return False
    return user

def get_token():
    from backend.database import get_db
    from sqlalchemy.orm import Session
    db: Session = next(get_db())
    user = authenticate_user(db, "testuser", "testpassword")
    if not user:
        return ""
    access_token = create_access_token(data={"sub": user.username})
    return access_token




    

