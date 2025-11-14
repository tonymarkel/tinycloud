"""
Streaming Service Routes
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List

from src.services.streaming.service import streaming_service
from src.services.streaming.models import (
    Stream, CreateStreamDetails,
    PutMessagesDetails, PutMessagesResult, GetMessagesResult
)

router = APIRouter()


@router.post("/streams", response_model=Stream)
async def create_stream(details: CreateStreamDetails):
    """Create a new stream"""
    try:
        return streaming_service.create_stream(details)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/streams/{streamId}", response_model=Stream)
async def get_stream(streamId: str):
    """Get a stream by ID"""
    stream = streaming_service.get_stream(streamId)
    if not stream:
        raise HTTPException(status_code=404, detail=f"Stream {streamId} not found")
    return stream


@router.get("/streams", response_model=List[Stream])
async def list_streams(
    compartmentId: str = Query(..., description="The OCID of the compartment")
):
    """List streams in a compartment"""
    return streaming_service.list_streams(compartmentId)


@router.delete("/streams/{streamId}")
async def delete_stream(streamId: str):
    """Delete a stream"""
    success = streaming_service.delete_stream(streamId)
    if not success:
        raise HTTPException(status_code=404, detail=f"Stream {streamId} not found")
    return {"status": "deleted"}


@router.post("/streams/{streamId}/messages", response_model=PutMessagesResult)
async def put_messages(streamId: str, details: PutMessagesDetails):
    """Put messages to a stream"""
    try:
        return streaming_service.put_messages(streamId, details.messages)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/streams/{streamId}/messages", response_model=GetMessagesResult)
async def get_messages(
    streamId: str,
    cursor: Optional[str] = Query(None, description="Cursor for pagination"),
    limit: int = Query(100, description="Maximum number of messages to return", le=10000)
):
    """Get messages from a stream"""
    try:
        return streaming_service.get_messages(streamId, cursor, limit)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
