from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os
import logging
from pathlib import Path

# Import database connection
from database import connect_to_mongo, close_mongo_connection

# Import routes
from routes import auth, dashboard, content, planning, notifications

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting up Project Overdrive API...")
    await connect_to_mongo()
    logger.info("Connected to MongoDB")
    yield
    # Shutdown
    logger.info("Shutting down...")
    await close_mongo_connection()

# Create FastAPI app with lifespan
app = FastAPI(
    title="Project Overdrive API",
    description="The Ultimate Content Creator Command Center API",
    version="2.0.0",
    lifespan=lifespan
)

# Create API router
api_router = APIRouter(prefix="/api")

# Add routes to API router
api_router.include_router(auth.router)
api_router.include_router(dashboard.router)
api_router.include_router(content.router)
api_router.include_router(planning.router)
api_router.include_router(notifications.router)

# Health check endpoint
@api_router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "message": "Project Overdrive API is running!",
        "version": "2.0.0"
    }

# Include API router
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Welcome to Project Overdrive 2.0!",
        "description": "The Ultimate Content Creator Command Center",
        "version": "2.0.0",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)