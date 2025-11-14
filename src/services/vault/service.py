"""
Vault Service Implementation
"""

import logging
import base64
from typing import List, Optional

from src.core.storage import storage_manager
from src.core.utils import generate_ocid, get_current_timestamp
from src.services.vault.models import (
    Vault, CreateVaultDetails,
    Secret, CreateSecretDetails,
    SecretBundle
)

logger = logging.getLogger(__name__)


class VaultService:
    """Vault service implementation"""
    
    def __init__(self):
        self.service_name = "vault"
        # Store secret values separately for security
        self.secret_values = {}
    
    # Vault operations
    def create_vault(self, details: CreateVaultDetails) -> Vault:
        """Create a new vault"""
        vault_id = generate_ocid("vault", "iad")
        
        vault = Vault(
            id=vault_id,
            compartmentId=details.compartmentId,
            displayName=details.displayName,
            vaultType=details.vaultType,
            lifecycleState="ACTIVE",
            timeCreated=get_current_timestamp(),
            managementEndpoint=f"http://localhost:8080/20180608/vaults/{vault_id}",
            cryptoEndpoint=f"http://localhost:8080/20180608/crypto/{vault_id}"
        )
        
        storage_manager.put(self.service_name, "vaults", vault_id, vault.model_dump())
        logger.info(f"Created vault {vault_id}")
        
        return vault
    
    def get_vault(self, vault_id: str) -> Optional[Vault]:
        """Get a vault by ID"""
        vault_data = storage_manager.get(self.service_name, "vaults", vault_id)
        if vault_data:
            return Vault(**vault_data)
        return None
    
    def list_vaults(self, compartment_id: str) -> List[Vault]:
        """List vaults in a compartment"""
        filters = {"compartmentId": compartment_id}
        vaults_data = storage_manager.list(self.service_name, "vaults", filters)
        return [Vault(**data) for data in vaults_data]
    
    def delete_vault(self, vault_id: str) -> bool:
        """Delete a vault"""
        # Check if vault has secrets
        secrets = storage_manager.list(self.service_name, "secrets", {"vaultId": vault_id})
        if secrets:
            raise ValueError(f"Vault {vault_id} contains secrets")
        
        success = storage_manager.delete(self.service_name, "vaults", vault_id)
        if success:
            logger.info(f"Deleted vault {vault_id}")
        return success
    
    # Secret operations
    def create_secret(self, details: CreateSecretDetails) -> Secret:
        """Create a new secret"""
        # Verify vault exists
        vault = self.get_vault(details.vaultId)
        if not vault:
            raise ValueError(f"Vault {details.vaultId} not found")
        
        secret_id = generate_ocid("secret", "iad")
        
        secret = Secret(
            id=secret_id,
            compartmentId=details.compartmentId,
            vaultId=details.vaultId,
            keyId=details.keyId,
            secretName=details.secretName,
            description=details.description,
            lifecycleState="ACTIVE",
            timeCreated=get_current_timestamp()
        )
        
        # Store secret content separately
        self.secret_values[secret_id] = {
            "versionNumber": 1,
            "content": details.secretContent
        }
        
        storage_manager.put(self.service_name, "secrets", secret_id, secret.model_dump())
        logger.info(f"Created secret {secret_id}")
        
        return secret
    
    def get_secret(self, secret_id: str) -> Optional[Secret]:
        """Get a secret by ID (metadata only)"""
        secret_data = storage_manager.get(self.service_name, "secrets", secret_id)
        if secret_data:
            return Secret(**secret_data)
        return None
    
    def list_secrets(self, compartment_id: str, vault_id: Optional[str] = None) -> List[Secret]:
        """List secrets in a compartment"""
        filters = {"compartmentId": compartment_id}
        if vault_id:
            filters["vaultId"] = vault_id
        
        secrets_data = storage_manager.list(self.service_name, "secrets", filters)
        return [Secret(**data) for data in secrets_data]
    
    def get_secret_bundle(self, secret_id: str) -> Optional[SecretBundle]:
        """Get secret bundle with content"""
        secret = self.get_secret(secret_id)
        if not secret:
            return None
        
        if secret_id not in self.secret_values:
            return None
        
        secret_value = self.secret_values[secret_id]
        
        bundle = SecretBundle(
            secretId=secret_id,
            versionNumber=secret_value["versionNumber"],
            secretBundleContent=secret_value["content"],
            timeCreated=secret.timeCreated,
            versionName=f"v{secret_value['versionNumber']}"
        )
        
        return bundle
    
    def delete_secret(self, secret_id: str) -> bool:
        """Delete a secret"""
        success = storage_manager.delete(self.service_name, "secrets", secret_id)
        if success:
            if secret_id in self.secret_values:
                del self.secret_values[secret_id]
            logger.info(f"Deleted secret {secret_id}")
        return success


# Global service instance
vault_service = VaultService()
