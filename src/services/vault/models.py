"""
Vault Service Models
"""

from typing import Optional, Dict
from pydantic import BaseModel


class CreateVaultDetails(BaseModel):
    """Request model for creating a vault"""
    compartmentId: str
    displayName: str
    vaultType: str = "DEFAULT"  # DEFAULT or VIRTUAL_PRIVATE


class Vault(BaseModel):
    """Vault model"""
    id: str
    compartmentId: str
    displayName: str
    vaultType: str
    lifecycleState: str  # CREATING, ACTIVE, DELETING, DELETED, PENDING_DELETION
    timeCreated: str
    managementEndpoint: str
    cryptoEndpoint: str


class CreateSecretDetails(BaseModel):
    """Request model for creating a secret"""
    compartmentId: str
    vaultId: str
    keyId: str
    secretName: str
    description: Optional[str] = None
    secretContent: Dict  # Contains 'content' (base64) and 'contentType'


class Secret(BaseModel):
    """Secret model"""
    id: str
    compartmentId: str
    vaultId: str
    keyId: str
    secretName: str
    description: Optional[str] = None
    lifecycleState: str  # CREATING, ACTIVE, UPDATING, DELETING, DELETED, FAILED
    timeCreated: str
    timeOfCurrentVersionExpiry: Optional[str] = None
    currentVersionNumber: int = 1


class SecretBundle(BaseModel):
    """Secret bundle with content"""
    secretId: str
    versionNumber: int
    secretBundleContent: Dict
    timeCreated: str
    versionName: str
