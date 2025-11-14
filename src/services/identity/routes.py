"""
Identity Service Routes
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List

from src.services.identity.service import identity_service
from src.services.identity.models import (
    User, CreateUserDetails,
    Group, CreateGroupDetails,
    UserGroupMembership, AddUserToGroupDetails,
    Policy, CreatePolicyDetails
)

router = APIRouter()


# User operations
@router.post("/users", response_model=User)
async def create_user(details: CreateUserDetails):
    """Create a new user"""
    try:
        return identity_service.create_user(details)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/users/{userId}", response_model=User)
async def get_user(userId: str):
    """Get a user by ID"""
    user = identity_service.get_user(userId)
    if not user:
        raise HTTPException(status_code=404, detail=f"User {userId} not found")
    return user


@router.get("/users", response_model=List[User])
async def list_users(
    compartmentId: str = Query(..., description="The OCID of the compartment")
):
    """List users in a compartment"""
    return identity_service.list_users(compartmentId)


@router.delete("/users/{userId}")
async def delete_user(userId: str):
    """Delete a user"""
    success = identity_service.delete_user(userId)
    if not success:
        raise HTTPException(status_code=404, detail=f"User {userId} not found")
    return {"status": "deleted"}


# Group operations
@router.post("/groups", response_model=Group)
async def create_group(details: CreateGroupDetails):
    """Create a new group"""
    try:
        return identity_service.create_group(details)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/groups/{groupId}", response_model=Group)
async def get_group(groupId: str):
    """Get a group by ID"""
    group = identity_service.get_group(groupId)
    if not group:
        raise HTTPException(status_code=404, detail=f"Group {groupId} not found")
    return group


@router.get("/groups", response_model=List[Group])
async def list_groups(
    compartmentId: str = Query(..., description="The OCID of the compartment")
):
    """List groups in a compartment"""
    return identity_service.list_groups(compartmentId)


@router.delete("/groups/{groupId}")
async def delete_group(groupId: str):
    """Delete a group"""
    success = identity_service.delete_group(groupId)
    if not success:
        raise HTTPException(status_code=404, detail=f"Group {groupId} not found")
    return {"status": "deleted"}


# Membership operations
@router.post("/userGroupMemberships", response_model=UserGroupMembership)
async def add_user_to_group(details: AddUserToGroupDetails):
    """Add a user to a group"""
    try:
        return identity_service.add_user_to_group(details)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/userGroupMemberships/{membershipId}")
async def remove_user_from_group(membershipId: str):
    """Remove a user from a group"""
    success = identity_service.remove_user_from_group(membershipId)
    if not success:
        raise HTTPException(status_code=404, detail=f"Membership {membershipId} not found")
    return {"status": "deleted"}


@router.get("/userGroupMemberships", response_model=List[UserGroupMembership])
async def list_memberships(
    compartmentId: str = Query(..., description="The OCID of the compartment"),
    userId: Optional[str] = Query(None, description="The OCID of the user"),
    groupId: Optional[str] = Query(None, description="The OCID of the group")
):
    """List user-group memberships"""
    return identity_service.list_user_group_memberships(compartmentId, userId, groupId)


# Policy operations
@router.post("/policies", response_model=Policy)
async def create_policy(details: CreatePolicyDetails):
    """Create a new policy"""
    try:
        return identity_service.create_policy(details)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/policies/{policyId}", response_model=Policy)
async def get_policy(policyId: str):
    """Get a policy by ID"""
    policy = identity_service.get_policy(policyId)
    if not policy:
        raise HTTPException(status_code=404, detail=f"Policy {policyId} not found")
    return policy


@router.get("/policies", response_model=List[Policy])
async def list_policies(
    compartmentId: str = Query(..., description="The OCID of the compartment")
):
    """List policies in a compartment"""
    return identity_service.list_policies(compartmentId)


@router.delete("/policies/{policyId}")
async def delete_policy(policyId: str):
    """Delete a policy"""
    success = identity_service.delete_policy(policyId)
    if not success:
        raise HTTPException(status_code=404, detail=f"Policy {policyId} not found")
    return {"status": "deleted"}
