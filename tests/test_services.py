"""
Test suite for TinyCloud services
"""

import pytest
import requests
import json

BASE_URL = "http://localhost:8080"
COMPARTMENT_ID = "ocid1.compartment.oc1..tinycloud"


@pytest.fixture
def api_client():
    """Create a test client"""
    return requests.Session()


def test_health_check(api_client):
    """Test health endpoint"""
    response = api_client.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_compute_service(api_client):
    """Test compute service operations"""
    # List shapes
    response = api_client.get(
        f"{BASE_URL}/20160918/shapes",
        params={"compartmentId": COMPARTMENT_ID}
    )
    assert response.status_code == 200
    shapes = response.json()
    assert len(shapes) > 0
    
    # Launch instance
    response = api_client.post(
        f"{BASE_URL}/20160918/instances",
        json={
            "availabilityDomain": "AD-1",
            "compartmentId": COMPARTMENT_ID,
            "shape": "VM.Standard2.1",
            "displayName": "test-instance"
        }
    )
    assert response.status_code == 200
    instance = response.json()
    assert instance["lifecycleState"] == "RUNNING"
    
    # Get instance
    instance_id = instance["id"]
    response = api_client.get(f"{BASE_URL}/20160918/instances/{instance_id}")
    assert response.status_code == 200


def test_objectstorage_service(api_client):
    """Test object storage service operations"""
    namespace = "tinycloud"
    
    # Create bucket
    response = api_client.post(
        f"{BASE_URL}/n/{namespace}/b",
        json={
            "name": "test-bucket",
            "compartmentId": COMPARTMENT_ID
        }
    )
    assert response.status_code == 200
    bucket = response.json()
    assert bucket["name"] == "test-bucket"
    
    # Upload object
    files = {'file': ('test.txt', b'test content', 'text/plain')}
    response = api_client.put(
        f"{BASE_URL}/n/{namespace}/b/test-bucket/o/test.txt",
        files=files
    )
    assert response.status_code == 200
    
    # Download object
    response = api_client.get(
        f"{BASE_URL}/n/{namespace}/b/test-bucket/o/test.txt"
    )
    assert response.status_code == 200
    assert response.content == b'test content'


def test_functions_service(api_client):
    """Test functions service operations"""
    # Create application
    response = api_client.post(
        f"{BASE_URL}/20181201/applications",
        json={
            "compartmentId": COMPARTMENT_ID,
            "displayName": "test-app",
            "subnetIds": ["ocid1.subnet.oc1..test"]
        }
    )
    assert response.status_code == 200
    app = response.json()
    
    # Create function
    response = api_client.post(
        f"{BASE_URL}/20181201/functions",
        json={
            "applicationId": app["id"],
            "displayName": "test-func",
            "image": "test/func:latest",
            "memoryInMBs": 128
        }
    )
    assert response.status_code == 200
    func = response.json()
    
    # Invoke function
    response = api_client.post(
        f"{BASE_URL}/20181201/functions/{func['id']}/actions/invoke",
        json={"test": "data"}
    )
    assert response.status_code == 200


def test_streaming_service(api_client):
    """Test streaming service operations"""
    # Create stream
    response = api_client.post(
        f"{BASE_URL}/20180418/streams",
        json={
            "name": "test-stream",
            "compartmentId": COMPARTMENT_ID,
            "partitions": 1
        }
    )
    assert response.status_code == 200
    stream = response.json()
    
    # Put messages
    response = api_client.post(
        f"{BASE_URL}/20180418/streams/{stream['id']}/messages",
        json={
            "messages": [
                {"key": "k1", "value": "v1"},
                {"key": "k2", "value": "v2"}
            ]
        }
    )
    assert response.status_code == 200
    result = response.json()
    assert result["failures"] == 0


def test_vault_service(api_client):
    """Test vault service operations"""
    # Create vault
    response = api_client.post(
        f"{BASE_URL}/20180608/vaults",
        json={
            "compartmentId": COMPARTMENT_ID,
            "displayName": "test-vault",
            "vaultType": "DEFAULT"
        }
    )
    assert response.status_code == 200
    vault = response.json()
    
    # Create secret
    response = api_client.post(
        f"{BASE_URL}/20180608/secrets",
        json={
            "compartmentId": COMPARTMENT_ID,
            "vaultId": vault["id"],
            "keyId": "ocid1.key.oc1..test",
            "secretName": "test-secret",
            "secretContent": {
                "content": "dGVzdHNlY3JldA==",
                "contentType": "BASE64"
            }
        }
    )
    assert response.status_code == 200


def test_identity_service(api_client):
    """Test identity service operations"""
    # Create user
    response = api_client.post(
        f"{BASE_URL}/20160918/users",
        json={
            "compartmentId": COMPARTMENT_ID,
            "name": "test-user",
            "description": "Test user"
        }
    )
    assert response.status_code == 200
    user = response.json()
    
    # Create group
    response = api_client.post(
        f"{BASE_URL}/20160918/groups",
        json={
            "compartmentId": COMPARTMENT_ID,
            "name": "test-group",
            "description": "Test group"
        }
    )
    assert response.status_code == 200
    group = response.json()
    
    # Add user to group
    response = api_client.post(
        f"{BASE_URL}/20160918/userGroupMemberships",
        json={
            "userId": user["id"],
            "groupId": group["id"]
        }
    )
    assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
