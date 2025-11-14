"""
Compute Service Implementation
"""

import logging
from typing import List, Optional
from datetime import datetime, timezone

from src.core.storage import storage_manager
from src.core.utils import generate_ocid, get_current_timestamp
from src.services.compute.models import Instance, LaunchInstanceDetails, Shape, Image
from src.config import settings

logger = logging.getLogger(__name__)


class ComputeService:
    """Compute service implementation"""
    
    def __init__(self):
        self.service_name = "compute"
        self._init_default_shapes()
        self._init_default_images()
    
    def _init_default_shapes(self):
        """Initialize default compute shapes"""
        shapes = storage_manager.list(self.service_name, "shapes")
        if not shapes:
            default_shapes = [
                Shape(
                    shape="VM.Standard2.1",
                    processorDescription="2.0 GHz Intel Xeon Platinum 8167M",
                    ocpus=1.0,
                    memoryInGBs=15.0,
                    networkingBandwidthInGbps=1.0
                ),
                Shape(
                    shape="VM.Standard2.2",
                    processorDescription="2.0 GHz Intel Xeon Platinum 8167M",
                    ocpus=2.0,
                    memoryInGBs=30.0,
                    networkingBandwidthInGbps=2.0
                ),
                Shape(
                    shape="VM.Standard.E3.Flex",
                    processorDescription="2.55 GHz AMD EPYC 7742",
                    ocpus=1.0,
                    memoryInGBs=16.0,
                    networkingBandwidthInGbps=1.0
                )
            ]
            for shape in default_shapes:
                storage_manager.put(self.service_name, "shapes", shape.shape, shape.model_dump())
    
    def _init_default_images(self):
        """Initialize default compute images"""
        images = storage_manager.list(self.service_name, "images")
        if not images:
            default_images = [
                Image(
                    id=generate_ocid("image", "iad"),
                    compartmentId=settings.default_compartment,
                    displayName="Oracle-Linux-7.9-2021.10.20-0",
                    operatingSystem="Oracle Linux",
                    operatingSystemVersion="7.9",
                    timeCreated=get_current_timestamp(),
                    sizeInMBs=47694
                ),
                Image(
                    id=generate_ocid("image", "iad"),
                    compartmentId=settings.default_compartment,
                    displayName="Oracle-Linux-8.5-2021.10.20-0",
                    operatingSystem="Oracle Linux",
                    operatingSystemVersion="8.5",
                    timeCreated=get_current_timestamp(),
                    sizeInMBs=47694
                ),
                Image(
                    id=generate_ocid("image", "iad"),
                    compartmentId=settings.default_compartment,
                    displayName="Canonical-Ubuntu-20.04-2021.10.20-0",
                    operatingSystem="Canonical Ubuntu",
                    operatingSystemVersion="20.04",
                    timeCreated=get_current_timestamp(),
                    sizeInMBs=2480
                )
            ]
            for image in default_images:
                storage_manager.put(self.service_name, "images", image.id, image.model_dump())
    
    def launch_instance(self, details: LaunchInstanceDetails) -> Instance:
        """Launch a new compute instance"""
        instance_id = generate_ocid("instance", "iad")
        
        # Get image if specified, otherwise use default
        if details.imageId:
            image = storage_manager.get(self.service_name, "images", details.imageId)
            if not image:
                raise ValueError(f"Image {details.imageId} not found")
        else:
            images = storage_manager.list(self.service_name, "images")
            if not images:
                raise ValueError("No images available")
            image = images[0]
            details.imageId = image["id"]
        
        instance = Instance(
            id=instance_id,
            compartmentId=details.compartmentId,
            availabilityDomain=details.availabilityDomain,
            displayName=details.displayName or f"instance-{instance_id[-8:]}",
            shape=details.shape,
            imageId=details.imageId,
            lifecycleState="RUNNING",
            timeCreated=get_current_timestamp(),
            metadata=details.metadata,
            faultDomain="FAULT-DOMAIN-1"
        )
        
        storage_manager.put(self.service_name, "instances", instance_id, instance.model_dump())
        logger.info(f"Launched instance {instance_id}")
        
        return instance
    
    def get_instance(self, instance_id: str) -> Optional[Instance]:
        """Get an instance by ID"""
        instance_data = storage_manager.get(self.service_name, "instances", instance_id)
        if instance_data:
            return Instance(**instance_data)
        return None
    
    def list_instances(self, compartment_id: str, availability_domain: Optional[str] = None) -> List[Instance]:
        """List instances in a compartment"""
        filters = {"compartmentId": compartment_id}
        if availability_domain:
            filters["availabilityDomain"] = availability_domain
        
        instances_data = storage_manager.list(self.service_name, "instances", filters)
        return [Instance(**data) for data in instances_data]
    
    def terminate_instance(self, instance_id: str) -> bool:
        """Terminate an instance"""
        instance = self.get_instance(instance_id)
        if not instance:
            return False
        
        # Update state to TERMINATED
        instance.lifecycleState = "TERMINATED"
        storage_manager.put(self.service_name, "instances", instance_id, instance.model_dump())
        
        logger.info(f"Terminated instance {instance_id}")
        return True
    
    def instance_action(self, instance_id: str, action: str) -> Optional[Instance]:
        """Perform an action on an instance"""
        instance = self.get_instance(instance_id)
        if not instance:
            return None
        
        action_map = {
            "START": "RUNNING",
            "STOP": "STOPPED",
            "RESET": "RUNNING",
            "SOFTRESET": "RUNNING"
        }
        
        if action not in action_map:
            raise ValueError(f"Invalid action: {action}")
        
        instance.lifecycleState = action_map[action]
        storage_manager.put(self.service_name, "instances", instance_id, instance.model_dump())
        
        logger.info(f"Performed action {action} on instance {instance_id}")
        return instance
    
    def list_shapes(self, compartment_id: str) -> List[Shape]:
        """List available shapes"""
        shapes_data = storage_manager.list(self.service_name, "shapes")
        return [Shape(**data) for data in shapes_data]
    
    def list_images(self, compartment_id: str, operating_system: Optional[str] = None) -> List[Image]:
        """List available images"""
        filters = {}
        if operating_system:
            filters["operatingSystem"] = operating_system
        
        images_data = storage_manager.list(self.service_name, "images", filters)
        return [Image(**data) for data in images_data]


# Global service instance
compute_service = ComputeService()
