"""
Block Storage Service Implementation
"""

import logging
from typing import List, Optional

from src.core.storage import storage_manager
from src.core.utils import generate_ocid, get_current_timestamp
from src.services.blockstorage.models import (
    Volume, CreateVolumeDetails,
    VolumeAttachment, VolumeAttachmentDetails
)

logger = logging.getLogger(__name__)


class BlockStorageService:
    """Block Storage service implementation"""
    
    def __init__(self):
        self.service_name = "blockstorage"
    
    def create_volume(self, details: CreateVolumeDetails) -> Volume:
        """Create a new volume"""
        volume_id = generate_ocid("volume", "iad")
        
        volume = Volume(
            id=volume_id,
            compartmentId=details.compartmentId,
            availabilityDomain=details.availabilityDomain,
            displayName=details.displayName or f"volume-{volume_id[-8:]}",
            sizeInGBs=details.sizeInGBs,
            sizeInMBs=details.sizeInGBs * 1024,
            lifecycleState="AVAILABLE",
            timeCreated=get_current_timestamp(),
            vpusPerGB=details.vpusPerGB or 10
        )
        
        storage_manager.put(self.service_name, "volumes", volume_id, volume.model_dump())
        logger.info(f"Created volume {volume_id}")
        
        return volume
    
    def get_volume(self, volume_id: str) -> Optional[Volume]:
        """Get a volume by ID"""
        volume_data = storage_manager.get(self.service_name, "volumes", volume_id)
        if volume_data:
            return Volume(**volume_data)
        return None
    
    def list_volumes(self, compartment_id: str, availability_domain: Optional[str] = None) -> List[Volume]:
        """List volumes in a compartment"""
        filters = {"compartmentId": compartment_id}
        if availability_domain:
            filters["availabilityDomain"] = availability_domain
        
        volumes_data = storage_manager.list(self.service_name, "volumes", filters)
        return [Volume(**data) for data in volumes_data]
    
    def delete_volume(self, volume_id: str) -> bool:
        """Delete a volume"""
        volume = self.get_volume(volume_id)
        if not volume:
            return False
        
        # Check if volume is attached
        attachments = storage_manager.list(
            self.service_name,
            "attachments",
            {"volumeId": volume_id, "lifecycleState": "ATTACHED"}
        )
        if attachments:
            raise ValueError(f"Volume {volume_id} is currently attached")
        
        volume.lifecycleState = "TERMINATED"
        storage_manager.put(self.service_name, "volumes", volume_id, volume.model_dump())
        
        logger.info(f"Deleted volume {volume_id}")
        return True
    
    def attach_volume(self, details: VolumeAttachmentDetails) -> VolumeAttachment:
        """Attach a volume to an instance"""
        # Verify volume exists
        volume = self.get_volume(details.volumeId)
        if not volume:
            raise ValueError(f"Volume {details.volumeId} not found")
        
        # Check if already attached
        existing = storage_manager.list(
            self.service_name,
            "attachments",
            {"volumeId": details.volumeId, "lifecycleState": "ATTACHED"}
        )
        if existing:
            raise ValueError(f"Volume {details.volumeId} is already attached")
        
        attachment_id = generate_ocid("volumeattachment", "iad")
        
        attachment = VolumeAttachment(
            id=attachment_id,
            compartmentId=volume.compartmentId,
            instanceId=details.instanceId,
            volumeId=details.volumeId,
            device=details.device or f"/dev/oracleoci/oraclevd{chr(97 + len(existing))}",
            displayName=details.displayName or f"attachment-{attachment_id[-8:]}",
            lifecycleState="ATTACHED",
            timeCreated=get_current_timestamp(),
            attachmentType=details.type
        )
        
        storage_manager.put(self.service_name, "attachments", attachment_id, attachment.model_dump())
        logger.info(f"Attached volume {details.volumeId} to instance {details.instanceId}")
        
        return attachment
    
    def detach_volume(self, attachment_id: str) -> bool:
        """Detach a volume"""
        attachment_data = storage_manager.get(self.service_name, "attachments", attachment_id)
        if not attachment_data:
            return False
        
        attachment = VolumeAttachment(**attachment_data)
        attachment.lifecycleState = "DETACHED"
        storage_manager.put(self.service_name, "attachments", attachment_id, attachment.model_dump())
        
        logger.info(f"Detached volume attachment {attachment_id}")
        return True
    
    def list_volume_attachments(self, compartment_id: str, instance_id: Optional[str] = None) -> List[VolumeAttachment]:
        """List volume attachments"""
        filters = {"compartmentId": compartment_id}
        if instance_id:
            filters["instanceId"] = instance_id
        
        attachments_data = storage_manager.list(self.service_name, "attachments", filters)
        return [VolumeAttachment(**data) for data in attachments_data]


# Global service instance
blockstorage_service = BlockStorageService()
