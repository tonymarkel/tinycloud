"""
Simple Example: Using TinyCloud REST API directly
This script demonstrates how to use TinyCloud without the OCI SDK
"""

import requests
import json

BASE_URL = "http://localhost:8080"
COMPARTMENT_ID = "ocid1.compartment.oc1..tinycloud"

print("TinyCloud REST API Example\n")

# 1. Create a compute instance
print("1. Creating compute instance...")
response = requests.post(
    f"{BASE_URL}/20160918/instances",
    json={
        "availabilityDomain": "AD-1",
        "compartmentId": COMPARTMENT_ID,
        "shape": "VM.Standard2.1",
        "displayName": "my-instance"
    }
)
instance = response.json()
print(f"   Created: {instance['displayName']} ({instance['id']})")

# 2. Create an object storage bucket
print("\n2. Creating object storage bucket...")
response = requests.post(
    f"{BASE_URL}/n/tinycloud/b",
    json={
        "name": "my-bucket",
        "compartmentId": COMPARTMENT_ID
    }
)
bucket = response.json()
print(f"   Created: {bucket['name']}")

# 3. Upload a file
print("\n3. Uploading file to bucket...")
files = {'file': ('hello.txt', b'Hello TinyCloud!', 'text/plain')}
response = requests.put(
    f"{BASE_URL}/n/tinycloud/b/my-bucket/o/hello.txt",
    files=files
)
obj = response.json()
print(f"   Uploaded: {obj['name']} ({obj['size']} bytes)")

# 4. Download the file
print("\n4. Downloading file from bucket...")
response = requests.get(
    f"{BASE_URL}/n/tinycloud/b/my-bucket/o/hello.txt"
)
print(f"   Content: {response.text}")

# 5. Create a function application
print("\n5. Creating function application...")
response = requests.post(
    f"{BASE_URL}/20181201/applications",
    json={
        "compartmentId": COMPARTMENT_ID,
        "displayName": "my-app",
        "subnetIds": ["ocid1.subnet.oc1..test"]
    }
)
app = response.json()
print(f"   Created: {app['displayName']} ({app['id']})")

# 6. Create a stream
print("\n6. Creating stream...")
response = requests.post(
    f"{BASE_URL}/20180418/streams",
    json={
        "name": "my-stream",
        "compartmentId": COMPARTMENT_ID,
        "partitions": 1
    }
)
stream = response.json()
print(f"   Created: {stream['name']} ({stream['id']})")

# 7. Put messages to stream
print("\n7. Putting messages to stream...")
response = requests.post(
    f"{BASE_URL}/20180418/streams/{stream['id']}/messages",
    json={
        "messages": [
            {"key": "msg1", "value": "Hello"},
            {"key": "msg2", "value": "World"}
        ]
    }
)
result = response.json()
print(f"   Sent {len(result['entries']) - result['failures']} messages")

# 8. Create a vault
print("\n8. Creating vault...")
response = requests.post(
    f"{BASE_URL}/20180608/vaults",
    json={
        "compartmentId": COMPARTMENT_ID,
        "displayName": "my-vault",
        "vaultType": "DEFAULT"
    }
)
vault = response.json()
print(f"   Created: {vault['displayName']} ({vault['id']})")

# 9. Create a user
print("\n9. Creating user...")
response = requests.post(
    f"{BASE_URL}/20160918/users",
    json={
        "compartmentId": COMPARTMENT_ID,
        "name": "john.doe",
        "description": "Test user"
    }
)
user = response.json()
print(f"   Created: {user['name']} ({user['id']})")

print("\n✅ All operations completed successfully!")
