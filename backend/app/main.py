import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import Base, engine
from .routers import auth, family, assets, holdings, portfolio

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Finance Super App API",
    description="Personal & family net worth tracker: holdings, live stock search, portfolio valuation.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(family.router)
app.include_router(assets.router)
app.include_router(holdings.router)
app.include_router(portfolio.router)


@app.on_event("startup")
def on_startup():
    # Creates tables if they don't exist yet. For production schema evolution,
    # switch to Alembic migrations (see backend/sql/schema.sql for the SQL Server DDL).
    Base.metadata.create_all(bind=engine)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}
this is not valid python(((
