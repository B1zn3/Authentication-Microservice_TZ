from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime
from typing import Optional


class UserRead(BaseModel):
    first_name: str
    last_name: str
    middle_name: str   

    model_config = ConfigDict(
        from_attributes=True 
    )


class UserUpdate(UserRead):
    pass

    model_config = ConfigDict(
        from_attributes=True 
    )

class UserUpdatePassword(BaseModel):
    password_hash: str
    new_password: str

class UserUpdateEmail(BaseModel):
    password_hash: str
    new_email: EmailStr


class LogoutResponse(BaseModel):
    message: str = "Successfully logout"

class DeleteResponse(BaseModel):
    message: str = "Successfully delete"
     
class UpdatePasswordResponse(BaseModel):
    message: str = "Successfully update password"

class UpdateEmailResponse(BaseModel):
    message: str = "Successfully update email"