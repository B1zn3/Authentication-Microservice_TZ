from datetime import datetime
from pydantic import BaseModel, EmailStr
from typing import List, Optional

class PermissionBase(BaseModel):
    name: str
    description: Optional[str] = None

class PermissionCreate(PermissionBase):
    pass

class PermissionResponse(PermissionBase):
    id: int

    class Config:
        from_attributes = True

class RoleBase(BaseModel):
    name: str
    description: Optional[str] = None

class RoleCreate(RoleBase):
    pass

class RoleUpdate(RoleBase):
    name: Optional[str] = None

class RoleResponse(RoleBase):
    id: int
    permissions: List[str] = [] 

    class Config:
        from_attributes = True

class UserRoleAssign(BaseModel):
    role_ids: List[int]

class UserRoleAssignment(UserRoleAssign):
    user_id: int
    

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime]
    roles: List[str] = [] 

    class Config:
        from_attributes = True

class UserUpdateAdmin(BaseModel):
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None

class RolePermissionAssignment(BaseModel):
    role_id: int
    permission_id: int

class DeleteUserResponse(BaseModel):
    message: str = "Successfully delete user"

class DeleteRoleResponse(BaseModel):
    message: str = "Successfully delete role"

class DeletePermissionResponse(BaseModel):
    message: str = "Successfully delete permission"