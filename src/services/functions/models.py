"""
Functions Service Models
"""

from typing import Optional, Dict, List
from pydantic import BaseModel


class CreateApplicationDetails(BaseModel):
    """Request model for creating an application"""
    compartmentId: str
    displayName: str
    subnetIds: List[str]
    config: Optional[Dict[str, str]] = {}


class Application(BaseModel):
    """Application model"""
    id: str
    compartmentId: str
    displayName: str
    lifecycleState: str  # CREATING, ACTIVE, INACTIVE, DELETING, DELETED, FAILED
    subnetIds: List[str]
    config: Dict[str, str] = {}
    timeCreated: str
    timeUpdated: str


class CreateFunctionDetails(BaseModel):
    """Request model for creating a function"""
    applicationId: str
    displayName: str
    image: str  # Container image
    memoryInMBs: int = 128
    timeoutInSeconds: int = 30
    config: Optional[Dict[str, str]] = {}


class Function(BaseModel):
    """Function model"""
    id: str
    applicationId: str
    compartmentId: str
    displayName: str
    lifecycleState: str  # CREATING, ACTIVE, INACTIVE, UPDATING, DELETING, DELETED, FAILED
    image: str
    imageDigest: str
    memoryInMBs: int
    timeoutInSeconds: int
    config: Dict[str, str] = {}
    timeCreated: str
    timeUpdated: str
    invokeEndpoint: str


class InvokeFunctionDetails(BaseModel):
    """Request model for invoking a function"""
    fnIntent: Optional[str] = "httprequest"
    fnInvokeType: Optional[str] = "sync"  # sync or detached


class InvocationResponse(BaseModel):
    """Response model for function invocation"""
    statusCode: int
    body: str
    headers: Dict[str, str] = {}
