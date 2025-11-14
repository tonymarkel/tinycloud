"""
Example: Using TinyCloud with OCI Python SDK
This script demonstrates how to use various TinyCloud services
"""

import oci
import json

# Configure the SDK to use TinyCloud
# Note: You'll need to have a dummy key file for the SDK to initialize
config = {
    "user": "ocid1.user.oc1..tinycloud",
    "key_file": "~/.oci/oci_api_key.pem",  # Create a dummy key file
    "fingerprint": "00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00",
    "tenancy": "ocid1.tenancy.oc1..tinycloud",
    "region": "us-ashburn-1"
}

# TinyCloud endpoint
TINYCLOUD_ENDPOINT = "http://localhost:8080"
COMPARTMENT_ID = "ocid1.compartment.oc1..tinycloud"

print("=" * 60)
print("TinyCloud Example - OCI Services Emulation")
print("=" * 60)

# 1. COMPUTE SERVICE
print("\n1. Testing Compute Service...")
compute_client = oci.core.ComputeClient(config)
compute_client.base_client.endpoint = f"{TINYCLOUD_ENDPOINT}/20160918"

# List available shapes
print("   - Listing compute shapes...")
shapes = compute_client.list_shapes(COMPARTMENT_ID)
print(f"   Found {len(shapes.data)} shapes")

# List available images
print("   - Listing compute images...")
images = compute_client.list_images(COMPARTMENT_ID)
print(f"   Found {len(images.data)} images")

# Launch an instance
print("   - Launching compute instance...")
launch_details = oci.core.models.LaunchInstanceDetails(
    availability_domain="AD-1",
    compartment_id=COMPARTMENT_ID,
    shape="VM.Standard2.1",
    display_name="test-instance",
    image_id=images.data[0].id if images.data else None
)
instance = compute_client.launch_instance(launch_details)
print(f"   Launched instance: {instance.data.id}")

# 2. OBJECT STORAGE SERVICE
print("\n2. Testing Object Storage Service...")
objectstorage_client = oci.object_storage.ObjectStorageClient(config)
objectstorage_client.base_client.endpoint = f"{TINYCLOUD_ENDPOINT}/n"

namespace = "tinycloud"

# Create a bucket
print("   - Creating bucket...")
bucket_details = oci.object_storage.models.CreateBucketDetails(
    name="test-bucket",
    compartment_id=COMPARTMENT_ID
)
bucket = objectstorage_client.create_bucket(namespace, bucket_details)
print(f"   Created bucket: {bucket.data.name}")

# Upload an object
print("   - Uploading object...")
test_content = b"Hello from TinyCloud!"
objectstorage_client.put_object(
    namespace,
    "test-bucket",
    "test-file.txt",
    test_content
)
print("   Uploaded object: test-file.txt")

# 3. FUNCTIONS SERVICE
print("\n3. Testing Functions Service...")
functions_client = oci.functions.FunctionsManagementClient(config)
functions_client.base_client.endpoint = f"{TINYCLOUD_ENDPOINT}/20181201"

# Create application
print("   - Creating function application...")
app_details = oci.functions.models.CreateApplicationDetails(
    compartment_id=COMPARTMENT_ID,
    display_name="test-app",
    subnet_ids=["ocid1.subnet.oc1..test"]
)
app = functions_client.create_application(app_details)
print(f"   Created application: {app.data.id}")

# Create function
print("   - Creating function...")
func_details = oci.functions.models.CreateFunctionDetails(
    application_id=app.data.id,
    display_name="hello-function",
    image="test/hello:latest",
    memory_in_mbs=128
)
func = functions_client.create_function(func_details)
print(f"   Created function: {func.data.id}")

# 4. BLOCK STORAGE SERVICE
print("\n4. Testing Block Storage Service...")
blockstorage_client = oci.core.BlockstorageClient(config)
blockstorage_client.base_client.endpoint = f"{TINYCLOUD_ENDPOINT}/20160918"

# Create volume
print("   - Creating block volume...")
volume_details = oci.core.models.CreateVolumeDetails(
    availability_domain="AD-1",
    compartment_id=COMPARTMENT_ID,
    display_name="test-volume",
    size_in_gbs=50
)
volume = blockstorage_client.create_volume(volume_details)
print(f"   Created volume: {volume.data.id}")

# 5. STREAMING SERVICE
print("\n5. Testing Streaming Service...")
streaming_client = oci.streaming.StreamAdminClient(config)
streaming_client.base_client.endpoint = f"{TINYCLOUD_ENDPOINT}/20180418"

# Create stream
print("   - Creating stream...")
stream_details = oci.streaming.models.CreateStreamDetails(
    name="test-stream",
    compartment_id=COMPARTMENT_ID,
    partitions=1
)
stream = streaming_client.create_stream(stream_details)
print(f"   Created stream: {stream.data.id}")

# 6. VAULT SERVICE
print("\n6. Testing Vault Service...")
vault_client = oci.vault.VaultsClient(config)
vault_client.base_client.endpoint = f"{TINYCLOUD_ENDPOINT}/20180608"

# Create vault
print("   - Creating vault...")
vault_details = oci.vault.models.CreateVaultDetails(
    compartment_id=COMPARTMENT_ID,
    display_name="test-vault",
    vault_type="DEFAULT"
)
vault = vault_client.create_vault(vault_details)
print(f"   Created vault: {vault.data.id}")

# 7. IDENTITY SERVICE
print("\n7. Testing Identity Service...")
identity_client = oci.identity.IdentityClient(config)
identity_client.base_client.endpoint = f"{TINYCLOUD_ENDPOINT}/20160918"

# Create user
print("   - Creating user...")
user_details = oci.identity.models.CreateUserDetails(
    compartment_id=COMPARTMENT_ID,
    name="test-user",
    description="Test user"
)
user = identity_client.create_user(user_details)
print(f"   Created user: {user.data.id}")

# Create group
print("   - Creating group...")
group_details = oci.identity.models.CreateGroupDetails(
    compartment_id=COMPARTMENT_ID,
    name="test-group",
    description="Test group"
)
group = identity_client.create_group(group_details)
print(f"   Created group: {group.data.id}")

print("\n" + "=" * 60)
print("All tests completed successfully!")
print("=" * 60)
