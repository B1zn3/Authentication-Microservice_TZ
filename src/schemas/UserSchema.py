from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime
from typing import Optional


class UserUpdate(BaseModel):
    first_name: Optional[str] = None  
    last_name: Optional[str] = None  
    middle_name: Optional[str] = None  
    email: Optional[EmailStr] = None  
    password: Optional[str] = None   

class UserRead(UserUpdate):
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

