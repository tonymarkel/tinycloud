"""
Object Storage Service Implementation
"""

import logging
import base64
import hashlib
from typing import List, Optional, Dict
from pathlib import Path

from src.core.storage import storage_manager
from src.core.utils import generate_etag, get_current_timestamp
from src.services.objectstorage.models import (
    Bucket, CreateBucketDetails, Object, ObjectSummary, PutObjectDetails
)
from src.config import settings

logger = logging.getLogger(__name__)


class ObjectStorageService:
    """Object Storage service implementation"""
    
    def __init__(self):
        self.service_name = "objectstorage"
        self.default_namespace = "tinycloud"
        self._init_storage_dir()
    
    def _init_storage_dir(self):
        """Initialize object storage directory"""
        storage_path = Path(settings.data_dir) / "objectstorage"
        storage_path.mkdir(parents=True, exist_ok=True)
    
    def _get_object_path(self, namespace: str, bucket_name: str, object_name: str) -> Path:
        """Get the file path for an object"""
        object_path = Path(settings.data_dir) / "objectstorage" / namespace / bucket_name / object_name
        object_path.parent.mkdir(parents=True, exist_ok=True)
        return object_path
    
    def create_bucket(self, namespace: str, details: CreateBucketDetails) -> Bucket:
        """Create a new bucket"""
        bucket_key = f"{namespace}:{details.name}"
        
        # Check if bucket already exists
        existing = storage_manager.get(self.service_name, "buckets", bucket_key)
        if existing:
            raise ValueError(f"Bucket {details.name} already exists")
        
        bucket = Bucket(
            name=details.name,
            namespace=namespace,
            compartmentId=details.compartmentId,
            createdBy="tinycloud-user",
            timeCreated=get_current_timestamp(),
            etag=generate_etag(),
            publicAccessType=details.publicAccessType,
            storageTier=details.storageTier,
            metadata=details.metadata
        )
        
        storage_manager.put(self.service_name, "buckets", bucket_key, bucket.model_dump())
        logger.info(f"Created bucket {details.name} in namespace {namespace}")
        
        return bucket
    
    def get_bucket(self, namespace: str, bucket_name: str) -> Optional[Bucket]:
        """Get a bucket by name"""
        bucket_key = f"{namespace}:{bucket_name}"
        bucket_data = storage_manager.get(self.service_name, "buckets", bucket_key)
        if bucket_data:
            return Bucket(**bucket_data)
        return None
    
    def list_buckets(self, namespace: str, compartment_id: str) -> List[Bucket]:
        """List buckets in a namespace"""
        all_buckets = storage_manager.list(self.service_name, "buckets")
        filtered_buckets = [
            Bucket(**bucket_data)
            for bucket_data in all_buckets
            if bucket_data.get("namespace") == namespace and bucket_data.get("compartmentId") == compartment_id
        ]
        return filtered_buckets
    
    def delete_bucket(self, namespace: str, bucket_name: str) -> bool:
        """Delete a bucket"""
        bucket_key = f"{namespace}:{bucket_name}"
        
        # Check if bucket has objects
        objects = self.list_objects(namespace, bucket_name)
        if objects:
            raise ValueError(f"Bucket {bucket_name} is not empty")
        
        success = storage_manager.delete(self.service_name, "buckets", bucket_key)
        if success:
            logger.info(f"Deleted bucket {bucket_name} from namespace {namespace}")
        return success
    
    def put_object(
        self, 
        namespace: str, 
        bucket_name: str, 
        object_name: str, 
        content: bytes,
        details: Optional[PutObjectDetails] = None
    ) -> Object:
        """Put an object in a bucket"""
        # Verify bucket exists
        bucket = self.get_bucket(namespace, bucket_name)
        if not bucket:
            raise ValueError(f"Bucket {bucket_name} not found")
        
        if details is None:
            details = PutObjectDetails()
        
        # Calculate MD5
        md5_hash = hashlib.md5(content).hexdigest()
        
        # Save object content to file
        object_path = self._get_object_path(namespace, bucket_name, object_name)
        with open(object_path, 'wb') as f:
            f.write(content)
        
        # Create object metadata
        object_key = f"{namespace}:{bucket_name}:{object_name}"
        obj = Object(
            name=object_name,
            namespace=namespace,
            bucket=bucket_name,
            size=len(content),
            etag=generate_etag(),
            md5=md5_hash,
            contentType=details.contentType,
            contentLanguage=details.contentLanguage,
            contentEncoding=details.contentEncoding,
            timeCreated=get_current_timestamp(),
            timeModified=get_current_timestamp(),
            metadata=details.metadata or {}
        )
        
        storage_manager.put(self.service_name, "objects", object_key, obj.model_dump())
        
        # Update bucket stats
        bucket.approximateCount += 1
        bucket.approximateSize += len(content)
        bucket_key = f"{namespace}:{bucket_name}"
        storage_manager.put(self.service_name, "buckets", bucket_key, bucket.model_dump())
        
        logger.info(f"Put object {object_name} in bucket {bucket_name}")
        return obj
    
    def get_object(self, namespace: str, bucket_name: str, object_name: str) -> Optional[tuple[Object, bytes]]:
        """Get an object and its content"""
        object_key = f"{namespace}:{bucket_name}:{object_name}"
        object_data = storage_manager.get(self.service_name, "objects", object_key)
        
        if not object_data:
            return None
        
        obj = Object(**object_data)
        
        # Read object content from file
        object_path = self._get_object_path(namespace, bucket_name, object_name)
        if not object_path.exists():
            return None
        
        with open(object_path, 'rb') as f:
            content = f.read()
        
        return obj, content
    
    def list_objects(
        self, 
        namespace: str, 
        bucket_name: str, 
        prefix: Optional[str] = None,
        limit: int = 100
    ) -> List[ObjectSummary]:
        """List objects in a bucket"""
        all_objects = storage_manager.list(self.service_name, "objects")
        
        filtered_objects = []
        for obj_data in all_objects:
            if obj_data.get("namespace") == namespace and obj_data.get("bucket") == bucket_name:
                if prefix is None or obj_data.get("name", "").startswith(prefix):
                    filtered_objects.append(ObjectSummary(
                        name=obj_data["name"],
                        size=obj_data["size"],
                        etag=obj_data["etag"],
                        md5=obj_data.get("md5"),
                        timeCreated=obj_data["timeCreated"],
                        timeModified=obj_data["timeModified"],
                        storageTier=obj_data.get("storageTier", "Standard")
                    ))
        
        return filtered_objects[:limit]
    
    def delete_object(self, namespace: str, bucket_name: str, object_name: str) -> bool:
        """Delete an object"""
        object_key = f"{namespace}:{bucket_name}:{object_name}"
        
        # Get object metadata
        object_data = storage_manager.get(self.service_name, "objects", object_key)
        if not object_data:
            return False
        
        # Delete object file
        object_path = self._get_object_path(namespace, bucket_name, object_name)
        if object_path.exists():
            object_path.unlink()
        
        # Delete object metadata
        success = storage_manager.delete(self.service_name, "objects", object_key)
        
        if success:
            # Update bucket stats
            bucket = self.get_bucket(namespace, bucket_name)
            if bucket:
                bucket.approximateCount = max(0, bucket.approximateCount - 1)
                bucket.approximateSize = max(0, bucket.approximateSize - object_data["size"])
                bucket_key = f"{namespace}:{bucket_name}"
                storage_manager.put(self.service_name, "buckets", bucket_key, bucket.model_dump())
            
            logger.info(f"Deleted object {object_name} from bucket {bucket_name}")
        
        return success


# Global service instance
objectstorage_service = ObjectStorageService()
