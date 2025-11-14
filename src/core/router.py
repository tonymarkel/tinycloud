"""
Core routing setup for all OCI services
"""

from fastapi import FastAPI
from src.services.compute.routes import router as compute_router
from src.services.objectstorage.routes import router as objectstorage_router
from src.services.functions.routes import router as functions_router
from src.services.blockstorage.routes import router as blockstorage_router
from src.services.streaming.routes import router as streaming_router
from src.services.vault.routes import router as vault_router
from src.services.identity.routes import router as identity_router


def setup_routes(app: FastAPI):
    """Setup all service routes"""
    
    # Compute service (shares API version with block storage and identity)
    app.include_router(
        compute_router,
        prefix="/20160918",
        tags=["compute"]
    )
    
    # Object Storage service
    app.include_router(
        objectstorage_router,
        prefix="/n",
        tags=["objectstorage"]
    )
    
    # Functions service
    app.include_router(
        functions_router,
        prefix="/20181201",
        tags=["functions"]
    )
    
    # Block Storage service (shares API version with compute)
    app.include_router(
        blockstorage_router,
        prefix="/20160918",
        tags=["blockstorage"]
    )
    
    # Streaming service
    app.include_router(
        streaming_router,
        prefix="/20180418",
        tags=["streaming"]
    )
    
    # Vault service
    app.include_router(
        vault_router,
        prefix="/20180608",
        tags=["vault"]
    )
    
    # Identity service (shares API version with compute)
    app.include_router(
        identity_router,
        prefix="/20160918",
        tags=["identity"]
    )
