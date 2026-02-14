from fastapi import FastAPI
import uvicorn

from src.api.v1.user_router import user_router
from src.api.v1.auth_router import auth_router
from src.api.v1.admin_router import admin_router
from src.models.seed import seed_initial_data



app = FastAPI(
    description="Auth Microservice",
    version="version 1.0.0"
)
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(admin_router)

@app.on_event("startup")
async def on_startup():
    await seed_initial_data()

if __name__ == '__main__':
    uvicorn.run('main:app', host='0.0.0.0', port=8000, reload=True)