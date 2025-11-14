"""
Configuration management for TinyCloud
"""

import os
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """Application settings"""
    
    # Server settings
    host: str = "0.0.0.0"
    port: int = 8080
    
    # Storage settings
    data_dir: str = "/tmp/tinycloud"
    
    # Logging
    log_level: str = "INFO"
    
    # OCI settings
    default_region: str = "us-ashburn-1"
    default_tenancy: str = "ocid1.tenancy.oc1..tinycloud"
    default_compartment: str = "ocid1.compartment.oc1..tinycloud"
    
    class Config:
        env_prefix = "TINYCLOUD_"
        case_sensitive = False


# Global settings instance
settings = Settings()

# Ensure data directory exists
Path(settings.data_dir).mkdir(parents=True, exist_ok=True)
