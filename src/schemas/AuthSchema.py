from pydantic import BaseModel, EmailStr


class UserLocalLogin(BaseModel):
    email: EmailStr
    password: str 

class UserLocalCreate(UserLocalLogin):
    first_name: str
    last_name: str
    middle_name: str