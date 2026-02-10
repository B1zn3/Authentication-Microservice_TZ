from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime
from typing import Optional


class UserRead(BaseModel):
    first_name: Optional[str] = None  
    last_name: Optional[str] = None  
    middle_name: Optional[str] = None  
    email: Optional[EmailStr] = None  

    model_config = ConfigDict(
        from_attributes=True 
    )


class UserUpdate(UserRead):
     password_hash: Optional[str] = None 



     

