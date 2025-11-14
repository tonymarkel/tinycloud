"""
Common utilities for OCI operations
"""

import uuid
from datetime import datetime, timezone
from typing import Optional


def generate_ocid(resource_type: str, region: str = "iad") -> str:
    """
    Generate a mock OCID (Oracle Cloud ID)
    Format: ocid1.<RESOURCE TYPE>.<REALM>.[REGION][.FUTURE USE].<UNIQUE ID>
    """
    realm = "oc1"
    unique_id = str(uuid.uuid4()).replace("-", "")[:20]
    return f"ocid1.{resource_type}.{realm}.{region}.{unique_id}"


def generate_etag() -> str:
    """Generate an ETag for object storage"""
    return str(uuid.uuid4())


def get_current_timestamp() -> str:
    """Get current timestamp in ISO 8601 format"""
    return datetime.now(timezone.utc).isoformat()


def parse_compartment_id(compartment_id: Optional[str]) -> str:
    """Parse and validate compartment ID"""
    if not compartment_id:
        from src.config import settings
        return settings.default_compartment
    return compartment_id
