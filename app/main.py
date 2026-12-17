from contextlib import asynccontextmanager

from fastapi import FastAPI

from . import database
from .routers import health, maps


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Wird einmal beim Start ausgeführt: Tabelle anlegen, falls sie fehlt
    database.init_db()
    yield


app = FastAPI(title="Karten-Backend", description="Backend von vom Roboter erstellten Karten", lifespan=lifespan, version="1.0.0")

app.include_router(health.router)
app.include_router(maps.router)