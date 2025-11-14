"""
Functions Service Routes
"""

from fastapi import APIRouter, HTTPException, Query, Request, Response
from typing import List

from src.services.functions.service import functions_service
from src.services.functions.models import (
    Application, CreateApplicationDetails,
    Function, CreateFunctionDetails,
    InvocationResponse
)

router = APIRouter()


# Application operations
@router.post("/applications", response_model=Application)
async def create_application(details: CreateApplicationDetails):
    """Create a new application"""
    try:
        return functions_service.create_application(details)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/applications/{applicationId}", response_model=Application)
async def get_application(applicationId: str):
    """Get an application by ID"""
    application = functions_service.get_application(applicationId)
    if not application:
        raise HTTPException(status_code=404, detail=f"Application {applicationId} not found")
    return application


@router.get("/applications", response_model=List[Application])
async def list_applications(
    compartmentId: str = Query(..., description="The OCID of the compartment")
):
    """List applications in a compartment"""
    return functions_service.list_applications(compartmentId)


@router.delete("/applications/{applicationId}")
async def delete_application(applicationId: str):
    """Delete an application"""
    try:
        success = functions_service.delete_application(applicationId)
        if not success:
            raise HTTPException(status_code=404, detail=f"Application {applicationId} not found")
        return {"status": "deleted"}
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


# Function operations
@router.post("/functions", response_model=Function)
async def create_function(details: CreateFunctionDetails):
    """Create a new function"""
    try:
        return functions_service.create_function(details)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/functions/{functionId}", response_model=Function)
async def get_function(functionId: str):
    """Get a function by ID"""
    function = functions_service.get_function(functionId)
    if not function:
        raise HTTPException(status_code=404, detail=f"Function {functionId} not found")
    return function


@router.get("/functions", response_model=List[Function])
async def list_functions(
    applicationId: str = Query(..., description="The OCID of the application")
):
    """List functions in an application"""
    return functions_service.list_functions(applicationId)


@router.delete("/functions/{functionId}")
async def delete_function(functionId: str):
    """Delete a function"""
    success = functions_service.delete_function(functionId)
    if not success:
        raise HTTPException(status_code=404, detail=f"Function {functionId} not found")
    return {"status": "deleted"}


# Function invocation
@router.post("/functions/{functionId}/actions/invoke")
async def invoke_function(functionId: str, request: Request):
    """Invoke a function"""
    try:
        body = await request.body()
        result = functions_service.invoke_function(functionId, body)
        return Response(
            content=result.body,
            status_code=result.statusCode,
            media_type="application/json",
            headers=result.headers
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
