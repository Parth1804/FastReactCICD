from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from backend import models, schemas, crud, auth
from backend.database import engine, get_db, Base
from sqlalchemy.orm import Session

Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.post("/register/", response_model=schemas.UserRead)
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user(db, username=user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    return crud.create_user(db=db, user=user)

@app.post("/token/", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = auth.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/items/", response_model=schemas.ItemRead)
def create_item(item: schemas.ItemCreate, db: Session = Depends(get_db), token: str = Depends(auth.oauth2_scheme)):
    username = auth.verify_token(token, HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials"))
    return crud.create_item(db=db, item=item)

@app.get("/items/", response_model=list[schemas.ItemRead])
def read_items(skip: int = 0, limit: int = 10, db: Session = Depends(get_db), token: str = Depends(auth.oauth2_scheme)):
    username = auth.verify_token(token, HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials"))
    items = crud.get_items(db, skip=skip, limit=limit)
    return items

@app.put("/items/{item_id}/", response_model=schemas.ItemRead)
def update_item(item_id: int, item: schemas.ItemCreate, db: Session = Depends(get_db), token: str = Depends(auth.oauth2_scheme)):
    username = auth.verify_token(token, HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials"))
    db_item = crud.update_item(db, item_id=item_id, item=item)
    if db_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return db_item

@app.delete("/items/{item_id}/", response_model=schemas.ItemRead)
def delete_item(item_id: int, db: Session = Depends(get_db), token: str = Depends(auth.oauth2_scheme)):
    username = auth.verify_token(token, HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials"))
    db_item = crud.delete_item(db, item_id=item_id)
    if db_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return db_item

