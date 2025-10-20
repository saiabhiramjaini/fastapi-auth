import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from src.db.session import async_engine, Base
from src.routes.auth_routes import router as auth_router
from src.routes.user_routes import router as user_router

logger = logging.getLogger(__name__)

# Configuration
APP_TITLE = "Auth API"
APP_VERSION = "1.0.0"
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize database
    try:
        async with async_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database connected and tables created!")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise
    
    yield
    
    # Shutdown: Cleanup database connections
    try:
        await async_engine.dispose()
        logger.info("Database disconnected!")
    except Exception as e:
        logger.error(f"Error during database shutdown: {e}")

app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    description="FastAPI Authentication Service",
    swagger_ui_parameters={"persistAuthorization": True},
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(user_router, prefix="/api/v1/users", tags=["Users"])

# Health check route
@app.get("/api/v1/health-check", tags=["Health"])
async def health_check():
    """Check if API is running and database is connected"""
    return {
        "status": "healthy",
        "message": "FastAPI Auth Service is running!",
        "version": APP_VERSION
    }

# Custom OpenAPI schema to add Bearer token security
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title=APP_TITLE,
        version=APP_VERSION,
        description="FastAPI Authentication Service with JWT Bearer tokens",
        routes=app.routes,
    )
    
    # Add Bearer token security scheme
    openapi_schema["components"]["securitySchemes"] = {
        "Bearer": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Enter your JWT token"
        }
    }
    
    # Apply security to all routes
    openapi_schema["security"] = [{"Bearer": []}]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi
