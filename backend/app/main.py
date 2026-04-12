from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import runs

app = FastAPI(title="W&B Dashboard API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.include_router(runs.router)
