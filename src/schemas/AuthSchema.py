from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime


class UserLogin(BaseModel):
    email: EmailStr
    password_hash: str 

class UserCreate(UserLogin):
    first_name: str
    last_name: str
    middle_name: str

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    first_name: str
    last_name: str
    middle_name: str
    is_active: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class LogoutResponse(BaseModel):
    message: str = "Successfully logout"

class DeleteResponse(BaseModel):
    message: str = "Successfully delete"