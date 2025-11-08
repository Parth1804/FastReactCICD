from pydantic import BaseModel, Field
from typing import List, Optional

class UserBase(BaseModel):
    username: str = Field(..., example="johndoe")
    password: str = Field(..., example="securepassword123")
    model_config = {"from_attributes": True}

class UserRead(BaseModel):
    id: int
    username: str

    model_config = {"from_attributes": True}

class UserCreate(UserBase):
    username: str = Field(..., example="johndoe")
    password: str = Field(..., example="securepassword123")
    
    
class Token(BaseModel):
    access_token: str
    token_type: str
    
class TokenData(BaseModel):
    username: Optional[str] = None
    
    
class ItemBase(BaseModel):
    title: str = Field(..., example="Sample Item")
    description: Optional[str] = Field(None, example="This is a sample item description.")
    
class ItemCreate(ItemBase):
    title: str = Field(..., example="Sample Item")
    description: Optional[str] = Field(None, example="This is a sample item description.")
    
class ItemRead(ItemBase):
    id: int = Field(..., example=1)
    
    class Config:
        orm_mode = True