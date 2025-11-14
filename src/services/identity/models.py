"""
Identity Service Models
"""

from typing import Optional, List
from pydantic import BaseModel


class CreateUserDetails(BaseModel):
    """Request model for creating a user"""
    compartmentId: str
    name: str
    description: str
    email: Optional[str] = None


class User(BaseModel):
    """User model"""
    id: str
    compartmentId: str
    name: str
    description: str
    email: Optional[str] = None
    lifecycleState: str  # CREATING, ACTIVE, INACTIVE, DELETING, DELETED
    timeCreated: str
    capabilities: dict = {
        "canUseConsolePassword": True,
        "canUseApiKeys": True,
        "canUseAuthTokens": True,
        "canUseSmtpCredentials": True,
        "canUseCustomerSecretKeys": True
    }


class CreateGroupDetails(BaseModel):
    """Request model for creating a group"""
    compartmentId: str
    name: str
    description: str


class Group(BaseModel):
    """Group model"""
    id: str
    compartmentId: str
    name: str
    description: str
    lifecycleState: str  # CREATING, ACTIVE, INACTIVE, DELETING, DELETED
    timeCreated: str


class AddUserToGroupDetails(BaseModel):
    """Request model for adding user to group"""
    userId: str
    groupId: str


class UserGroupMembership(BaseModel):
    """User-Group membership model"""
    id: str
    userId: str
    groupId: str
    compartmentId: str
    lifecycleState: str
    timeCreated: str


class CreatePolicyDetails(BaseModel):
    """Request model for creating a policy"""
    compartmentId: str
    name: str
    description: str
    statements: List[str]


class Policy(BaseModel):
    """Policy model"""
    id: str
    compartmentId: str
    name: str
    description: str
    statements: List[str]
    lifecycleState: str  # CREATING, ACTIVE, INACTIVE, DELETING, DELETED
    timeCreated: str
