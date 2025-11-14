"""
Vault Service Routes
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List

from src.services.vault.service import vault_service
from src.services.vault.models import (
    Vault, CreateVaultDetails,
    Secret, CreateSecretDetails,
    SecretBundle
)

router = APIRouter()


# Vault operations
@router.post("/vaults", response_model=Vault)
async def create_vault(details: CreateVaultDetails):
    """Create a new vault"""
    try:
        return vault_service.create_vault(details)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/vaults/{vaultId}", response_model=Vault)
async def get_vault(vaultId: str):
    """Get a vault by ID"""
    vault = vault_service.get_vault(vaultId)
    if not vault:
        raise HTTPException(status_code=404, detail=f"Vault {vaultId} not found")
    return vault


@router.get("/vaults", response_model=List[Vault])
async def list_vaults(
    compartmentId: str = Query(..., description="The OCID of the compartment")
):
    """List vaults in a compartment"""
    return vault_service.list_vaults(compartmentId)


@router.delete("/vaults/{vaultId}")
async def delete_vault(vaultId: str):
    """Delete a vault"""
    try:
        success = vault_service.delete_vault(vaultId)
        if not success:
            raise HTTPException(status_code=404, detail=f"Vault {vaultId} not found")
        return {"status": "deleted"}
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


# Secret operations
@router.post("/secrets", response_model=Secret)
async def create_secret(details: CreateSecretDetails):
    """Create a new secret"""
    try:
        return vault_service.create_secret(details)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/secrets/{secretId}", response_model=Secret)
async def get_secret(secretId: str):
    """Get secret metadata"""
    secret = vault_service.get_secret(secretId)
    if not secret:
        raise HTTPException(status_code=404, detail=f"Secret {secretId} not found")
    return secret


@router.get("/secrets", response_model=List[Secret])
async def list_secrets(
    compartmentId: str = Query(..., description="The OCID of the compartment"),
    vaultId: Optional[str] = Query(None, description="The OCID of the vault")
):
    """List secrets in a compartment"""
    return vault_service.list_secrets(compartmentId, vaultId)


@router.get("/secretbundles/{secretId}", response_model=SecretBundle)
async def get_secret_bundle(secretId: str):
    """Get secret bundle with content"""
    bundle = vault_service.get_secret_bundle(secretId)
    if not bundle:
        raise HTTPException(status_code=404, detail=f"Secret {secretId} not found")
    return bundle


@router.delete("/secrets/{secretId}")
async def delete_secret(secretId: str):
    """Delete a secret"""
    success = vault_service.delete_secret(secretId)
    if not success:
        raise HTTPException(status_code=404, detail=f"Secret {secretId} not found")
    return {"status": "deleted"}
