from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from weather_api.config import settings
from weather_api.db import init_db
from weather_api.routers import cities, health, weather


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db(settings.db_path)
    yield


app = FastAPI(title="Weather API", debug=settings.debug, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(weather.router, prefix="/api")
app.include_router(cities.router, prefix="/api")
