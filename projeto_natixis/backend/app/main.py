from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth_router, process_router, admin_router

app = FastAPI(title="Onboarding App API")

# Allow the frontend (running on a different port/origin) to call this API.
# Tighten this once the frontend's real origin is known.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(process_router.router)
app.include_router(admin_router.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
