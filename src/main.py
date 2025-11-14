"""
TinyCloud - Local OCI Emulator
Main application entry point
"""

import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from src.config import settings
from src.core.router import setup_routes
from src.core.storage import storage_manager

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for startup and shutdown"""
    logger.info(f"Starting TinyCloud on {settings.host}:{settings.port}")
    logger.info(f"Data directory: {settings.data_dir}")
    
    # Initialize storage
    storage_manager.initialize()
    
    yield
    
    # Cleanup
    logger.info("Shutting down TinyCloud")
    storage_manager.cleanup()


# Create FastAPI app
app = FastAPI(
    title="TinyCloud - Local OCI Emulator",
    description="A locally emulated version of Oracle Cloud Infrastructure",
    version="0.1.0",
    lifespan=lifespan
)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "tinycloud",
        "version": "0.1.0"
    }


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "TinyCloud - Local OCI Emulator",
        "version": "0.1.0",
        "endpoints": {
            "compute": "/20160918",
            "objectstorage": "/n/{namespaceName}",
            "functions": "/20181201",
            "blockstorage": "/20160918",
            "streaming": "/20180418",
            "vault": "/20180608",
            "identity": "/20160918"
        }
    }


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "code": "InternalError",
            "message": str(exc)
        }
    )


# Setup service routes
setup_routes(app)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host=settings.host,
        port=settings.port,
        reload=False,
        log_level=settings.log_level.lower()
    )
