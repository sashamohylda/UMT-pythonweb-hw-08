from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database.db import Base, engine
from app.models.contact import Contact  # noqa: F401 — needed for Base.metadata
from app.routers.contacts import router as contacts_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create all tables on startup (if they don't exist yet)
    Base.metadata.create_all(bind=engine)
    yield
    # Clean up resources on shutdown (if needed)


app = FastAPI(
    lifespan=lifespan,
    title="Contacts API",
    description=(
        "REST API для зберігання та управління контактами. "
        "Побудовано з використанням FastAPI та SQLAlchemy (PostgreSQL)."
    ),
    version="1.0.0",
    contact={
        "name": "Contacts API",
        "url": "https://github.com/your-username/UMT-pythonweb-hw-08",
    },
)

app.include_router(contacts_router)


@app.get("/", tags=["Root"], summary="Головна сторінка")
def root():
    return {
        "message": "Contacts API is running",
        "docs": "/docs",
        "redoc": "/redoc",
    }
