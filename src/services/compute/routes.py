"""
Compute Service Routes
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List

from src.services.compute.service import compute_service
from src.services.compute.models import LaunchInstanceDetails, Instance, InstanceActionDetails, Shape, Image

router = APIRouter()


@router.post("/instances", response_model=Instance)
async def launch_instance(details: LaunchInstanceDetails):
    """Launch a new compute instance"""
    try:
        return compute_service.launch_instance(details)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/instances/{instanceId}", response_model=Instance)
async def get_instance(instanceId: str):
    """Get an instance by ID"""
    instance = compute_service.get_instance(instanceId)
    if not instance:
        raise HTTPException(status_code=404, detail=f"Instance {instanceId} not found")
    return instance


@router.get("/instances", response_model=List[Instance])
async def list_instances(
    compartmentId: str = Query(..., description="The OCID of the compartment"),
    availabilityDomain: Optional[str] = Query(None, description="The name of the availability domain")
):
    """List instances in a compartment"""
    return compute_service.list_instances(compartmentId, availabilityDomain)


@router.delete("/instances/{instanceId}")
async def terminate_instance(instanceId: str):
    """Terminate an instance"""
    success = compute_service.terminate_instance(instanceId)
    if not success:
        raise HTTPException(status_code=404, detail=f"Instance {instanceId} not found")
    return {"status": "terminated"}


@router.post("/instances/{instanceId}", response_model=Instance)
async def instance_action(instanceId: str, details: InstanceActionDetails):
    """Perform an action on an instance (start, stop, reset)"""
    try:
        instance = compute_service.instance_action(instanceId, details.action)
        if not instance:
            raise HTTPException(status_code=404, detail=f"Instance {instanceId} not found")
        return instance
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/shapes", response_model=List[Shape])
async def list_shapes(
    compartmentId: str = Query(..., description="The OCID of the compartment")
):
    """List available compute shapes"""
    return compute_service.list_shapes(compartmentId)


@router.get("/images", response_model=List[Image])
async def list_images(
    compartmentId: str = Query(..., description="The OCID of the compartment"),
    operatingSystem: Optional[str] = Query(None, description="The image's operating system")
):
    """List available compute images"""
    return compute_service.list_images(compartmentId, operatingSystem)
