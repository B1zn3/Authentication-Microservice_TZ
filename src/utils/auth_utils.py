from src.core.config import setting
from fastapi import HTTPException, status
from datetime import datetime, timedelta
from jose import JWTError, jwt


class JWTToken:
    
    @classmethod
    def create_access_token(cls, data: dict, expires_delta: timedelta | None = None):
        to_encode = data.copy()
        expire = datetime.now() + (expires_delta or timedelta(minutes=setting.ACCESS_TOKEN_EXPIRE_MINUTES))
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, setting.SECRET_KEY, algorithm=setting.ALGORITHM)
    setting

    @classmethod
    def create_refresh_token(cls, data: dict, expires_delta: timedelta | None = None):
        to_encode = data.copy()
        expire = datetime.now() + (expires_delta or timedelta(days=setting.REFRESH_TOKEN_EXPIRE_DAYS))
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, setting.SECRET_KEY, algorithm=setting.ALGORITHM)

    @classmethod
    def decode_token(cls, token: str):
        try:
            payload = jwt.decode(
                token, 
                setting.SECRET_KEY, 
                algorithms=[setting.ALGORITHM]
            )
            return payload
        except JWTError as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token",
                headers={"WWW-Authenticate": "Bearer"}
            )