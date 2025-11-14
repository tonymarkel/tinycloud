"""
Storage management for TinyCloud
Provides in-memory storage with optional persistence
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from threading import Lock
from src.config import settings

logger = logging.getLogger(__name__)


class StorageManager:
    """In-memory storage manager for all services"""
    
    def __init__(self):
        self.data: Dict[str, Dict[str, Any]] = {}
        self.lock = Lock()
        self.initialized = False
        
    def initialize(self):
        """Initialize storage from disk if available"""
        if self.initialized:
            return
            
        storage_file = Path(settings.data_dir) / "tinycloud.json"
        
        if storage_file.exists():
            try:
                with open(storage_file, 'r') as f:
                    self.data = json.load(f)
                logger.info(f"Loaded data from {storage_file}")
            except Exception as e:
                logger.error(f"Failed to load data: {e}")
                self._init_empty_storage()
        else:
            self._init_empty_storage()
            
        self.initialized = True
    
    def _init_empty_storage(self):
        """Initialize empty storage structure"""
        self.data = {
            "compute": {"instances": {}, "images": {}, "shapes": {}},
            "objectstorage": {"buckets": {}, "objects": {}},
            "functions": {"applications": {}, "functions": {}},
            "blockstorage": {"volumes": {}, "attachments": {}},
            "streaming": {"streams": {}, "messages": {}},
            "vault": {"vaults": {}, "secrets": {}},
            "identity": {"users": {}, "groups": {}, "policies": {}}
        }
        
    def persist(self):
        """Save current state to disk"""
        storage_file = Path(settings.data_dir) / "tinycloud.json"
        try:
            with open(storage_file, 'w') as f:
                json.dump(self.data, f, indent=2, default=str)
            logger.debug(f"Persisted data to {storage_file}")
        except Exception as e:
            logger.error(f"Failed to persist data: {e}")
    
    def get_service_data(self, service: str) -> Dict[str, Any]:
        """Get data for a specific service"""
        with self.lock:
            return self.data.get(service, {})
    
    def set_service_data(self, service: str, data: Dict[str, Any]):
        """Set data for a specific service"""
        with self.lock:
            self.data[service] = data
            self.persist()
    
    def get(self, service: str, resource_type: str, resource_id: str) -> Optional[Any]:
        """Get a specific resource"""
        with self.lock:
            return self.data.get(service, {}).get(resource_type, {}).get(resource_id)
    
    def put(self, service: str, resource_type: str, resource_id: str, resource_data: Any):
        """Store a resource"""
        with self.lock:
            if service not in self.data:
                self.data[service] = {}
            if resource_type not in self.data[service]:
                self.data[service][resource_type] = {}
            self.data[service][resource_type][resource_id] = resource_data
            self.persist()
    
    def delete(self, service: str, resource_type: str, resource_id: str) -> bool:
        """Delete a resource"""
        with self.lock:
            if service in self.data and resource_type in self.data[service]:
                if resource_id in self.data[service][resource_type]:
                    del self.data[service][resource_type][resource_id]
                    self.persist()
                    return True
            return False
    
    def list(self, service: str, resource_type: str, filters: Optional[Dict[str, Any]] = None) -> List[Any]:
        """List resources with optional filtering"""
        with self.lock:
            resources = self.data.get(service, {}).get(resource_type, {}).values()
            
            if filters:
                filtered = []
                for resource in resources:
                    match = True
                    for key, value in filters.items():
                        if resource.get(key) != value:
                            match = False
                            break
                    if match:
                        filtered.append(resource)
                return list(filtered)
            
            return list(resources)
    
    def cleanup(self):
        """Cleanup and final persist"""
        self.persist()


# Global storage manager instance
storage_manager = StorageManager()
