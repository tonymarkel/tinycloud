"""
Block Storage Service Models
"""

from typing import Optional
from pydantic import BaseModel


class CreateVolumeDetails(BaseModel):
    """Request model for creating a volume"""
    availabilityDomain: str
    compartmentId: str
    displayName: Optional[str] = None
    sizeInGBs: int = 50
    vpusPerGB: Optional[int] = 10  # Volume Performance Units per GB


class Volume(BaseModel):
    """Volume model"""
    id: str
    compartmentId: str
    availabilityDomain: str
    displayName: str
    sizeInGBs: int
    sizeInMBs: int
    lifecycleState: str  # PROVISIONING, AVAILABLE, TERMINATING, TERMINATED, FAULTY
    timeCreated: str
    vpusPerGB: int
    isHydrated: bool = True


class VolumeAttachmentDetails(BaseModel):
    """Request model for attaching a volume"""
    instanceId: str
    volumeId: str
    device: Optional[str] = None
    displayName: Optional[str] = None
    type: str = "iscsi"  # iscsi, paravirtualized


class VolumeAttachment(BaseModel):
    """Volume attachment model"""
    id: str
    compartmentId: str
    instanceId: str
    volumeId: str
    device: str
    displayName: str
    lifecycleState: str  # ATTACHING, ATTACHED, DETACHING, DETACHED
    timeCreated: str
    attachmentType: str
