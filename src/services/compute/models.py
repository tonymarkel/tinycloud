"""
Compute Service Models
"""

from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime


class LaunchInstanceDetails(BaseModel):
    """Request model for launching an instance"""
    availabilityDomain: str
    compartmentId: str
    shape: str
    displayName: Optional[str] = None
    imageId: Optional[str] = None
    metadata: Optional[dict] = {}
    subnetId: Optional[str] = None
    
    
class Instance(BaseModel):
    """Instance model"""
    id: str
    compartmentId: str
    availabilityDomain: str
    displayName: str
    shape: str
    imageId: str
    lifecycleState: str  # PROVISIONING, RUNNING, STOPPING, STOPPED, TERMINATED
    timeCreated: str
    metadata: dict = {}
    region: str = "us-ashburn-1"
    faultDomain: Optional[str] = None
    
    
class InstanceActionDetails(BaseModel):
    """Request model for instance actions"""
    action: str  # START, STOP, RESET, SOFTRESET


class Shape(BaseModel):
    """Compute shape model"""
    shape: str
    processorDescription: str
    ocpus: float
    memoryInGBs: float
    networkingBandwidthInGbps: float
    

class Image(BaseModel):
    """Compute image model"""
    id: str
    compartmentId: str
    displayName: str
    operatingSystem: str
    operatingSystemVersion: str
    lifecycleState: str = "AVAILABLE"
    timeCreated: str
    sizeInMBs: int
