"""
Streaming Service Implementation
"""

import logging
import base64
from typing import List, Optional
from collections import deque

from src.core.storage import storage_manager
from src.core.utils import generate_ocid, get_current_timestamp
from src.services.streaming.models import (
    Stream, CreateStreamDetails,
    PutMessagesResult, GetMessagesResult
)

logger = logging.getLogger(__name__)


class StreamingService:
    """Streaming service implementation"""
    
    def __init__(self):
        self.service_name = "streaming"
        # In-memory message queues per stream
        self.message_queues = {}
    
    def create_stream(self, details: CreateStreamDetails) -> Stream:
        """Create a new stream"""
        stream_id = generate_ocid("stream", "iad")
        
        stream = Stream(
            id=stream_id,
            name=details.name,
            compartmentId=details.compartmentId,
            partitions=details.partitions,
            retentionInHours=details.retentionInHours or 24,
            lifecycleState="ACTIVE",
            timeCreated=get_current_timestamp(),
            messagesEndpoint=f"http://localhost:8080/20180418/streams/{stream_id}/messages"
        )
        
        storage_manager.put(self.service_name, "streams", stream_id, stream.model_dump())
        self.message_queues[stream_id] = deque(maxlen=10000)  # Max 10k messages
        
        logger.info(f"Created stream {stream_id}")
        return stream
    
    def get_stream(self, stream_id: str) -> Optional[Stream]:
        """Get a stream by ID"""
        stream_data = storage_manager.get(self.service_name, "streams", stream_id)
        if stream_data:
            return Stream(**stream_data)
        return None
    
    def list_streams(self, compartment_id: str) -> List[Stream]:
        """List streams in a compartment"""
        filters = {"compartmentId": compartment_id}
        streams_data = storage_manager.list(self.service_name, "streams", filters)
        return [Stream(**data) for data in streams_data]
    
    def delete_stream(self, stream_id: str) -> bool:
        """Delete a stream"""
        success = storage_manager.delete(self.service_name, "streams", stream_id)
        if success:
            if stream_id in self.message_queues:
                del self.message_queues[stream_id]
            logger.info(f"Deleted stream {stream_id}")
        return success
    
    def put_messages(self, stream_id: str, messages: List[dict]) -> PutMessagesResult:
        """Put messages to a stream"""
        stream = self.get_stream(stream_id)
        if not stream:
            raise ValueError(f"Stream {stream_id} not found")
        
        if stream_id not in self.message_queues:
            self.message_queues[stream_id] = deque(maxlen=10000)
        
        entries = []
        failures = 0
        
        for msg in messages:
            try:
                message_data = {
                    "key": msg.get("key", ""),
                    "value": msg.get("value", ""),
                    "offset": len(self.message_queues[stream_id]),
                    "partition": 0,
                    "timestamp": get_current_timestamp()
                }
                self.message_queues[stream_id].append(message_data)
                entries.append({
                    "error": None,
                    "errorMessage": None,
                    "offset": message_data["offset"]
                })
            except Exception as e:
                failures += 1
                entries.append({
                    "error": "InternalError",
                    "errorMessage": str(e),
                    "offset": None
                })
        
        logger.info(f"Put {len(messages)} messages to stream {stream_id}")
        return PutMessagesResult(failures=failures, entries=entries)
    
    def get_messages(self, stream_id: str, cursor: Optional[str] = None, limit: int = 100) -> GetMessagesResult:
        """Get messages from a stream"""
        stream = self.get_stream(stream_id)
        if not stream:
            raise ValueError(f"Stream {stream_id} not found")
        
        if stream_id not in self.message_queues:
            self.message_queues[stream_id] = deque(maxlen=10000)
        
        # Simple cursor is just the offset
        offset = 0
        if cursor:
            try:
                offset = int(base64.b64decode(cursor).decode('utf-8'))
            except:
                offset = 0
        
        messages = []
        queue = list(self.message_queues[stream_id])
        
        for i in range(offset, min(offset + limit, len(queue))):
            messages.append(queue[i])
        
        # Generate next cursor
        next_offset = offset + len(messages)
        next_cursor = base64.b64encode(str(next_offset).encode('utf-8')).decode('utf-8')
        
        return GetMessagesResult(messages=messages, cursor=next_cursor)


# Global service instance
streaming_service = StreamingService()
