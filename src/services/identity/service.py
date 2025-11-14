"""
Identity Service Implementation
"""

import logging
from typing import List, Optional

from src.core.storage import storage_manager
from src.core.utils import generate_ocid, get_current_timestamp
from src.services.identity.models import (
    User, CreateUserDetails,
    Group, CreateGroupDetails,
    UserGroupMembership, AddUserToGroupDetails,
    Policy, CreatePolicyDetails
)

logger = logging.getLogger(__name__)


class IdentityService:
    """Identity service implementation"""
    
    def __init__(self):
        self.service_name = "identity"
    
    # User operations
    def create_user(self, details: CreateUserDetails) -> User:
        """Create a new user"""
        user_id = generate_ocid("user", "iad")
        
        user = User(
            id=user_id,
            compartmentId=details.compartmentId,
            name=details.name,
            description=details.description,
            email=details.email,
            lifecycleState="ACTIVE",
            timeCreated=get_current_timestamp()
        )
        
        storage_manager.put(self.service_name, "users", user_id, user.model_dump())
        logger.info(f"Created user {user_id}")
        
        return user
    
    def get_user(self, user_id: str) -> Optional[User]:
        """Get a user by ID"""
        user_data = storage_manager.get(self.service_name, "users", user_id)
        if user_data:
            return User(**user_data)
        return None
    
    def list_users(self, compartment_id: str) -> List[User]:
        """List users in a compartment"""
        filters = {"compartmentId": compartment_id}
        users_data = storage_manager.list(self.service_name, "users", filters)
        return [User(**data) for data in users_data]
    
    def delete_user(self, user_id: str) -> bool:
        """Delete a user"""
        # Remove user from all groups
        memberships = storage_manager.list(self.service_name, "memberships", {"userId": user_id})
        for membership in memberships:
            storage_manager.delete(self.service_name, "memberships", membership["id"])
        
        success = storage_manager.delete(self.service_name, "users", user_id)
        if success:
            logger.info(f"Deleted user {user_id}")
        return success
    
    # Group operations
    def create_group(self, details: CreateGroupDetails) -> Group:
        """Create a new group"""
        group_id = generate_ocid("group", "iad")
        
        group = Group(
            id=group_id,
            compartmentId=details.compartmentId,
            name=details.name,
            description=details.description,
            lifecycleState="ACTIVE",
            timeCreated=get_current_timestamp()
        )
        
        storage_manager.put(self.service_name, "groups", group_id, group.model_dump())
        logger.info(f"Created group {group_id}")
        
        return group
    
    def get_group(self, group_id: str) -> Optional[Group]:
        """Get a group by ID"""
        group_data = storage_manager.get(self.service_name, "groups", group_id)
        if group_data:
            return Group(**group_data)
        return None
    
    def list_groups(self, compartment_id: str) -> List[Group]:
        """List groups in a compartment"""
        filters = {"compartmentId": compartment_id}
        groups_data = storage_manager.list(self.service_name, "groups", filters)
        return [Group(**data) for data in groups_data]
    
    def delete_group(self, group_id: str) -> bool:
        """Delete a group"""
        # Remove all memberships
        memberships = storage_manager.list(self.service_name, "memberships", {"groupId": group_id})
        for membership in memberships:
            storage_manager.delete(self.service_name, "memberships", membership["id"])
        
        success = storage_manager.delete(self.service_name, "groups", group_id)
        if success:
            logger.info(f"Deleted group {group_id}")
        return success
    
    # Membership operations
    def add_user_to_group(self, details: AddUserToGroupDetails) -> UserGroupMembership:
        """Add a user to a group"""
        # Verify user and group exist
        user = self.get_user(details.userId)
        if not user:
            raise ValueError(f"User {details.userId} not found")
        
        group = self.get_group(details.groupId)
        if not group:
            raise ValueError(f"Group {details.groupId} not found")
        
        # Check if membership already exists
        existing = storage_manager.list(
            self.service_name,
            "memberships",
            {"userId": details.userId, "groupId": details.groupId}
        )
        if existing:
            raise ValueError(f"User {details.userId} is already in group {details.groupId}")
        
        membership_id = generate_ocid("membership", "iad")
        
        membership = UserGroupMembership(
            id=membership_id,
            userId=details.userId,
            groupId=details.groupId,
            compartmentId=user.compartmentId,
            lifecycleState="ACTIVE",
            timeCreated=get_current_timestamp()
        )
        
        storage_manager.put(self.service_name, "memberships", membership_id, membership.model_dump())
        logger.info(f"Added user {details.userId} to group {details.groupId}")
        
        return membership
    
    def remove_user_from_group(self, membership_id: str) -> bool:
        """Remove a user from a group"""
        success = storage_manager.delete(self.service_name, "memberships", membership_id)
        if success:
            logger.info(f"Removed membership {membership_id}")
        return success
    
    def list_user_group_memberships(self, compartment_id: str, user_id: Optional[str] = None, group_id: Optional[str] = None) -> List[UserGroupMembership]:
        """List user-group memberships"""
        filters = {"compartmentId": compartment_id}
        if user_id:
            filters["userId"] = user_id
        if group_id:
            filters["groupId"] = group_id
        
        memberships_data = storage_manager.list(self.service_name, "memberships", filters)
        return [UserGroupMembership(**data) for data in memberships_data]
    
    # Policy operations
    def create_policy(self, details: CreatePolicyDetails) -> Policy:
        """Create a new policy"""
        policy_id = generate_ocid("policy", "iad")
        
        policy = Policy(
            id=policy_id,
            compartmentId=details.compartmentId,
            name=details.name,
            description=details.description,
            statements=details.statements,
            lifecycleState="ACTIVE",
            timeCreated=get_current_timestamp()
        )
        
        storage_manager.put(self.service_name, "policies", policy_id, policy.model_dump())
        logger.info(f"Created policy {policy_id}")
        
        return policy
    
    def get_policy(self, policy_id: str) -> Optional[Policy]:
        """Get a policy by ID"""
        policy_data = storage_manager.get(self.service_name, "policies", policy_id)
        if policy_data:
            return Policy(**policy_data)
        return None
    
    def list_policies(self, compartment_id: str) -> List[Policy]:
        """List policies in a compartment"""
        filters = {"compartmentId": compartment_id}
        policies_data = storage_manager.list(self.service_name, "policies", filters)
        return [Policy(**data) for data in policies_data]
    
    def delete_policy(self, policy_id: str) -> bool:
        """Delete a policy"""
        success = storage_manager.delete(self.service_name, "policies", policy_id)
        if success:
            logger.info(f"Deleted policy {policy_id}")
        return success


# Global service instance
identity_service = IdentityService()
