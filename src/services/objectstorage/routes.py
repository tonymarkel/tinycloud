"""
Object Storage Service Routes
"""

from fastapi import APIRouter, HTTPException, Query, UploadFile, File, Response
from typing import Optional, List

from src.services.objectstorage.service import objectstorage_service
from src.services.objectstorage.models import (
    CreateBucketDetails, Bucket, Object, ObjectSummary, PutObjectDetails
)

router = APIRouter()


# Bucket operations
@router.post("/{namespaceName}/b", response_model=Bucket)
async def create_bucket(namespaceName: str, details: CreateBucketDetails):
    """Create a new bucket"""
    try:
        return objectstorage_service.create_bucket(namespaceName, details)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/{namespaceName}/b/{bucketName}", response_model=Bucket)
async def get_bucket(namespaceName: str, bucketName: str):
    """Get a bucket by name"""
    bucket = objectstorage_service.get_bucket(namespaceName, bucketName)
    if not bucket:
        raise HTTPException(status_code=404, detail=f"Bucket {bucketName} not found")
    return bucket


@router.get("/{namespaceName}/b", response_model=List[Bucket])
async def list_buckets(
    namespaceName: str,
    compartmentId: str = Query(..., description="The OCID of the compartment")
):
    """List buckets in a namespace"""
    return objectstorage_service.list_buckets(namespaceName, compartmentId)


@router.delete("/{namespaceName}/b/{bucketName}")
async def delete_bucket(namespaceName: str, bucketName: str):
    """Delete a bucket"""
    try:
        success = objectstorage_service.delete_bucket(namespaceName, bucketName)
        if not success:
            raise HTTPException(status_code=404, detail=f"Bucket {bucketName} not found")
        return {"status": "deleted"}
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


# Object operations
@router.put("/{namespaceName}/b/{bucketName}/o/{objectName}", response_model=Object)
async def put_object(
    namespaceName: str,
    bucketName: str,
    objectName: str,
    file: UploadFile = File(...)
):
    """Upload an object to a bucket"""
    try:
        content = await file.read()
        details = PutObjectDetails(contentType=file.content_type or "application/octet-stream")
        return objectstorage_service.put_object(namespaceName, bucketName, objectName, content, details)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/{namespaceName}/b/{bucketName}/o/{objectName}")
async def get_object(namespaceName: str, bucketName: str, objectName: str):
    """Download an object from a bucket"""
    result = objectstorage_service.get_object(namespaceName, bucketName, objectName)
    if not result:
        raise HTTPException(status_code=404, detail=f"Object {objectName} not found")
    
    obj, content = result
    return Response(
        content=content,
        media_type=obj.contentType,
        headers={
            "ETag": obj.etag,
            "Content-Length": str(obj.size),
            "Last-Modified": obj.timeModified
        }
    )


@router.get("/{namespaceName}/b/{bucketName}/o", response_model=List[ObjectSummary])
async def list_objects(
    namespaceName: str,
    bucketName: str,
    prefix: Optional[str] = Query(None, description="Object name prefix"),
    limit: int = Query(100, description="Maximum number of items to return", le=1000)
):
    """List objects in a bucket"""
    return objectstorage_service.list_objects(namespaceName, bucketName, prefix, limit)


@router.delete("/{namespaceName}/b/{bucketName}/o/{objectName}")
async def delete_object(namespaceName: str, bucketName: str, objectName: str):
    """Delete an object"""
    success = objectstorage_service.delete_object(namespaceName, bucketName, objectName)
    if not success:
        raise HTTPException(status_code=404, detail=f"Object {objectName} not found")
    return {"status": "deleted"}
