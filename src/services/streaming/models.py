"""
Streaming Service Models
"""

from typing import Optional, List
from pydantic import BaseModel


class CreateStreamDetails(BaseModel):
    """Request model for creating a stream"""
    name: str
    compartmentId: str
    partitions: int = 1
    retentionInHours: Optional[int] = 24


class Stream(BaseModel):
    """Stream model"""
    id: str
    name: str
    compartmentId: str
    partitions: int
    retentionInHours: int
    lifecycleState: str  # CREATING, ACTIVE, DELETING, DELETED, FAILED
    timeCreated: str
    messagesEndpoint: str


class PutMessagesDetails(BaseModel):
    """Request model for putting messages"""
    messages: List[dict]  # Each dict has 'key' and 'value'


class PutMessagesResult(BaseModel):
    """Response model for putting messages"""
    failures: int
    entries: List[dict]


class GetMessagesResult(BaseModel):
    """Response model for getting messages"""
    messages: List[dict]
    cursor: str
