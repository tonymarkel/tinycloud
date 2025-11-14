"""
Functions Service Implementation
"""

import logging
import json
from typing import List, Optional

from src.core.storage import storage_manager
from src.core.utils import generate_ocid, get_current_timestamp
from src.services.functions.models import (
    Application, CreateApplicationDetails,
    Function, CreateFunctionDetails,
    InvocationResponse
)
from src.config import settings

logger = logging.getLogger(__name__)


class FunctionsService:
    """Functions service implementation"""
    
    def __init__(self):
        self.service_name = "functions"
    
    # Application operations
    def create_application(self, details: CreateApplicationDetails) -> Application:
        """Create a new application"""
        app_id = generate_ocid("fnapp", "iad")
        
        application = Application(
            id=app_id,
            compartmentId=details.compartmentId,
            displayName=details.displayName,
            lifecycleState="ACTIVE",
            subnetIds=details.subnetIds,
            config=details.config or {},
            timeCreated=get_current_timestamp(),
            timeUpdated=get_current_timestamp()
        )
        
        storage_manager.put(self.service_name, "applications", app_id, application.model_dump())
        logger.info(f"Created application {app_id}")
        
        return application
    
    def get_application(self, application_id: str) -> Optional[Application]:
        """Get an application by ID"""
        app_data = storage_manager.get(self.service_name, "applications", application_id)
        if app_data:
            return Application(**app_data)
        return None
    
    def list_applications(self, compartment_id: str) -> List[Application]:
        """List applications in a compartment"""
        filters = {"compartmentId": compartment_id}
        apps_data = storage_manager.list(self.service_name, "applications", filters)
        return [Application(**data) for data in apps_data]
    
    def delete_application(self, application_id: str) -> bool:
        """Delete an application"""
        # Check if application has functions
        functions = storage_manager.list(
            self.service_name, 
            "functions", 
            {"applicationId": application_id}
        )
        if functions:
            raise ValueError(f"Application {application_id} has active functions")
        
        success = storage_manager.delete(self.service_name, "applications", application_id)
        if success:
            logger.info(f"Deleted application {application_id}")
        return success
    
    # Function operations
    def create_function(self, details: CreateFunctionDetails) -> Function:
        """Create a new function"""
        # Verify application exists
        app = self.get_application(details.applicationId)
        if not app:
            raise ValueError(f"Application {details.applicationId} not found")
        
        function_id = generate_ocid("fnfunc", "iad")
        
        function = Function(
            id=function_id,
            applicationId=details.applicationId,
            compartmentId=app.compartmentId,
            displayName=details.displayName,
            lifecycleState="ACTIVE",
            image=details.image,
            imageDigest="sha256:mock-digest",
            memoryInMBs=details.memoryInMBs,
            timeoutInSeconds=details.timeoutInSeconds,
            config=details.config or {},
            timeCreated=get_current_timestamp(),
            timeUpdated=get_current_timestamp(),
            invokeEndpoint=f"http://localhost:8080/20181201/functions/{function_id}/actions/invoke"
        )
        
        storage_manager.put(self.service_name, "functions", function_id, function.model_dump())
        logger.info(f"Created function {function_id}")
        
        return function
    
    def get_function(self, function_id: str) -> Optional[Function]:
        """Get a function by ID"""
        func_data = storage_manager.get(self.service_name, "functions", function_id)
        if func_data:
            return Function(**func_data)
        return None
    
    def list_functions(self, application_id: str) -> List[Function]:
        """List functions in an application"""
        filters = {"applicationId": application_id}
        funcs_data = storage_manager.list(self.service_name, "functions", filters)
        return [Function(**data) for data in funcs_data]
    
    def delete_function(self, function_id: str) -> bool:
        """Delete a function"""
        success = storage_manager.delete(self.service_name, "functions", function_id)
        if success:
            logger.info(f"Deleted function {function_id}")
        return success
    
    def invoke_function(self, function_id: str, body: bytes) -> InvocationResponse:
        """Invoke a function"""
        function = self.get_function(function_id)
        if not function:
            raise ValueError(f"Function {function_id} not found")
        
        # Mock function invocation
        # In a real implementation, this would execute the container
        logger.info(f"Invoking function {function_id}")
        
        # Parse input if JSON
        try:
            input_data = json.loads(body.decode('utf-8')) if body else {}
        except:
            input_data = {"raw": body.decode('utf-8', errors='ignore')}
        
        # Mock response
        response_body = {
            "message": "Function executed successfully (mocked)",
            "function": function.displayName,
            "input": input_data,
            "timestamp": get_current_timestamp()
        }
        
        return InvocationResponse(
            statusCode=200,
            body=json.dumps(response_body),
            headers={"Content-Type": "application/json"}
        )


# Global service instance
functions_service = FunctionsService()
