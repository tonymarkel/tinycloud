"""
Object Storage Service Models
"""

from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime


class CreateBucketDetails(BaseModel):
    """Request model for creating a bucket"""
    name: str
    compartmentId: str
    publicAccessType: Optional[str] = "NoPublicAccess"  # NoPublicAccess, ObjectRead, ObjectReadWithoutList
    storageTier: Optional[str] = "Standard"  # Standard, Archive
    metadata: Optional[dict] = {}


class Bucket(BaseModel):
    """Bucket model"""
    name: str
    namespace: str
    compartmentId: str
    createdBy: str
    timeCreated: str
    etag: str
    publicAccessType: str
    storageTier: str
    approximateCount: int = 0
    approximateSize: int = 0
    metadata: dict = {}


class ObjectSummary(BaseModel):
    """Object summary for listing"""
    name: str
    size: int
    etag: str
    md5: Optional[str] = None
    timeCreated: str
    timeModified: str
    storageTier: str = "Standard"


class Object(BaseModel):
    """Full object model"""
    name: str
    namespace: str
    bucket: str
    size: int
    etag: str
    md5: Optional[str] = None
    contentType: str = "application/octet-stream"
    contentLanguage: Optional[str] = None
    contentEncoding: Optional[str] = None
    timeCreated: str
    timeModified: str
    storageTier: str = "Standard"
    metadata: dict = {}


class PutObjectDetails(BaseModel):
    """Metadata for putting an object"""
    contentType: Optional[str] = "application/octet-stream"
    contentLanguage: Optional[str] = None
    contentEncoding: Optional[str] = None
    metadata: Optional[dict] = {}
