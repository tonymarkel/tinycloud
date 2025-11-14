"""
Block Storage Service Routes
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List

from src.services.blockstorage.service import blockstorage_service
from src.services.blockstorage.models import (
    Volume, CreateVolumeDetails,
    VolumeAttachment, VolumeAttachmentDetails
)

router = APIRouter()


@router.post("/volumes", response_model=Volume)
async def create_volume(details: CreateVolumeDetails):
    """Create a new block volume"""
    try:
        return blockstorage_service.create_volume(details)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/volumes/{volumeId}", response_model=Volume)
async def get_volume(volumeId: str):
    """Get a volume by ID"""
    volume = blockstorage_service.get_volume(volumeId)
    if not volume:
        raise HTTPException(status_code=404, detail=f"Volume {volumeId} not found")
    return volume


@router.get("/volumes", response_model=List[Volume])
async def list_volumes(
    compartmentId: str = Query(..., description="The OCID of the compartment"),
    availabilityDomain: Optional[str] = Query(None, description="The name of the availability domain")
):
    """List volumes in a compartment"""
    return blockstorage_service.list_volumes(compartmentId, availabilityDomain)


@router.delete("/volumes/{volumeId}")
async def delete_volume(volumeId: str):
    """Delete a volume"""
    try:
        success = blockstorage_service.delete_volume(volumeId)
        if not success:
            raise HTTPException(status_code=404, detail=f"Volume {volumeId} not found")
        return {"status": "terminated"}
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.post("/volumeAttachments", response_model=VolumeAttachment)
async def attach_volume(details: VolumeAttachmentDetails):
    """Attach a volume to an instance"""
    try:
        return blockstorage_service.attach_volume(details)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/volumeAttachments/{attachmentId}")
async def detach_volume(attachmentId: str):
    """Detach a volume"""
    success = blockstorage_service.detach_volume(attachmentId)
    if not success:
        raise HTTPException(status_code=404, detail=f"Attachment {attachmentId} not found")
    return {"status": "detached"}


@router.get("/volumeAttachments", response_model=List[VolumeAttachment])
async def list_volume_attachments(
    compartmentId: str = Query(..., description="The OCID of the compartment"),
    instanceId: Optional[str] = Query(None, description="The OCID of the instance")
):
    """List volume attachments"""
    return blockstorage_service.list_volume_attachments(compartmentId, instanceId)
