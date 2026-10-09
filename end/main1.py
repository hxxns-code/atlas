from fastapi import FastAPI
from .api import router
from .admin import router as admin_router
from .auth import router as auth_router

app = FastAPI(
    title="Atlas Backend",
    description="AI healthcare receptionist backend",
    version="1.0.0"
)

app.include_router(router)
app.include_router(admin_router)
app.include_router(auth_router)

@app.get("/")
def root():
    return {
        "status": "ok",
        "service": "Atlas backend",
        "message": "Atlas backend is running."
    }