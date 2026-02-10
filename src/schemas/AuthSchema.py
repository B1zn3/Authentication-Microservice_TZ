from pydantic import BaseModel, EmailStr


class UserLogin(BaseModel):
    email: EmailStr
    password: str 

class UserCreate(UserLogin):
    first_name: str
    last_name: str
    middle_name: str