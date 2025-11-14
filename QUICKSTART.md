# TinyCloud - Getting Started

## Quick Start Guide

### Prerequisites

- Python 3.11+ (Python 3.13 supported)
- Optional: Docker and Docker Compose (for containerized deployment)

### Start TinyCloud

**Option 1: Local Python (Recommended - No Docker needed)**
```bash
./start-local.sh
```

This will:
- Create a virtual environment if needed
- Install all dependencies
- Start TinyCloud on http://localhost:8080

**Option 2: Manual Local Setup**
```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run TinyCloud
export PYTHONPATH=$(pwd)
python src/main.py
```

**Option 3: Using Docker Compose**
```bash
docker-compose up -d
```

**Option 4: Using Docker directly**
```bash
docker build -t tinycloud .
docker run -p 8080:8080 tinycloud
```

### Verify Installation

Check that TinyCloud is running:
```bash
curl http://localhost:8080/health
```

Expected response:
```json
{
  "status": "healthy",
  "service": "tinycloud",
  "version": "0.1.0"
}
```

## Using TinyCloud

### REST API Examples

#### 1. Compute Service - Launch an Instance

```bash
curl -X POST http://localhost:8080/20160918/instances \
  -H "Content-Type: application/json" \
  -d '{
    "availabilityDomain": "AD-1",
    "compartmentId": "ocid1.compartment.oc1..tinycloud",
    "shape": "VM.Standard2.1",
    "displayName": "my-instance"
  }'
```

#### 2. Object Storage - Create Bucket and Upload File

```bash
# Create bucket
curl -X POST http://localhost:8080/n/tinycloud/b \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-bucket",
    "compartmentId": "ocid1.compartment.oc1..tinycloud"
  }'

# Upload file
curl -X PUT http://localhost:8080/n/tinycloud/b/my-bucket/o/hello.txt \
  -F "file=@/path/to/file.txt"

# Download file
curl http://localhost:8080/n/tinycloud/b/my-bucket/o/hello.txt
```

#### 3. Functions - Create Application and Function

```bash
# Create application
curl -X POST http://localhost:8080/20181201/applications \
  -H "Content-Type: application/json" \
  -d '{
    "compartmentId": "ocid1.compartment.oc1..tinycloud",
    "displayName": "my-app",
    "subnetIds": ["ocid1.subnet.oc1..test"]
  }'

# Create function (replace APP_ID with actual ID from above)
curl -X POST http://localhost:8080/20181201/functions \
  -H "Content-Type: application/json" \
  -d '{
    "applicationId": "APP_ID",
    "displayName": "hello-function",
    "image": "my/function:latest",
    "memoryInMBs": 128
  }'
```

#### 4. Streaming - Create Stream and Send Messages

```bash
# Create stream
STREAM_RESPONSE=$(curl -X POST http://localhost:8080/20180418/streams \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-stream",
    "compartmentId": "ocid1.compartment.oc1..tinycloud",
    "partitions": 1
  }')

STREAM_ID=$(echo $STREAM_RESPONSE | jq -r '.id')

# Put messages
curl -X POST http://localhost:8080/20180418/streams/$STREAM_ID/messages \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"key": "msg1", "value": "Hello"},
      {"key": "msg2", "value": "World"}
    ]
  }'

# Get messages
curl "http://localhost:8080/20180418/streams/$STREAM_ID/messages?limit=10"
```

#### 5. Vault - Create Vault and Secret

```bash
# Create vault
curl -X POST http://localhost:8080/20180608/vaults \
  -H "Content-Type: application/json" \
  -d '{
    "compartmentId": "ocid1.compartment.oc1..tinycloud",
    "displayName": "my-vault",
    "vaultType": "DEFAULT"
  }'

# Create secret
curl -X POST http://localhost:8080/20180608/secrets \
  -H "Content-Type: application/json" \
  -d '{
    "compartmentId": "ocid1.compartment.oc1..tinycloud",
    "vaultId": "VAULT_ID",
    "keyId": "ocid1.key.oc1..test",
    "secretName": "database-password",
    "secretContent": {
      "content": "bXlzdXBlcnNlY3JldHBhc3N3b3Jk",
      "contentType": "BASE64"
    }
  }'
```

#### 6. Identity - Create User and Group

```bash
# Create user
curl -X POST http://localhost:8080/20160918/users \
  -H "Content-Type: application/json" \
  -d '{
    "compartmentId": "ocid1.compartment.oc1..tinycloud",
    "name": "john.doe",
    "description": "Developer"
  }'

# Create group
curl -X POST http://localhost:8080/20160918/groups \
  -H "Content-Type: application/json" \
  -d '{
    "compartmentId": "ocid1.compartment.oc1..tinycloud",
    "name": "developers",
    "description": "Development team"
  }'
```

### Using with OCI Python SDK

```python
import oci

# Configure SDK
config = {
    "user": "ocid1.user.oc1..tinycloud",
    "key_file": "~/.oci/oci_api_key.pem",
    "fingerprint": "00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00",
    "tenancy": "ocid1.tenancy.oc1..tinycloud",
    "region": "us-ashburn-1"
}

# Create compute client
compute = oci.core.ComputeClient(config)
compute.base_client.endpoint = "http://localhost:8080/20160918"

# Launch instance
instance = compute.launch_instance(
    oci.core.models.LaunchInstanceDetails(
        availability_domain="AD-1",
        compartment_id="ocid1.compartment.oc1..tinycloud",
        shape="VM.Standard2.1",
        display_name="test-instance"
    )
)
print(f"Instance ID: {instance.data.id}")
```

## Running Examples

Run the provided example scripts:

```bash
# Simple REST API example
python examples/simple_rest_example.py

# Full OCI SDK example (requires oci package)
pip install oci
python examples/example_usage.py
```

## API Documentation

Interactive API documentation is available at:
- **Swagger UI**: http://localhost:8080/docs
- **ReDoc**: http://localhost:8080/redoc

## Common Operations

### View Logs
```bash
docker-compose logs -f
```

### Stop TinyCloud
```bash
./stop.sh
# or
docker-compose down
```

### Reset All Data
```bash
docker-compose down -v
rm -rf /tmp/tinycloud
```

### Access Container Shell
```bash
docker-compose exec tinycloud /bin/bash
```

## Service Endpoints

| Service | Path Prefix | OCI Equivalent |
|---------|------------|----------------|
| Compute | `/20160918` | EC2 |
| Object Storage | `/n/{namespace}` | S3 |
| Functions | `/20181201` | Lambda |
| Block Storage | `/20160918` | EBS |
| Streaming | `/20180418` | SQS/Kinesis |
| Vault | `/20180608` | KMS/Secrets Manager |
| Identity | `/20160918` | IAM |

## Configuration

Set environment variables in `docker-compose.yml` or when running locally:

```bash
export TINYCLOUD_PORT=8080
export TINYCLOUD_DATA_DIR=/path/to/data
export TINYCLOUD_LOG_LEVEL=DEBUG
python src/main.py
```

## Troubleshooting

### Port Already in Use
```bash
# Change port in docker-compose.yml or:
docker-compose down
lsof -ti:8080 | xargs kill -9
docker-compose up
```

### Container Won't Start
```bash
docker-compose logs
docker-compose down -v
docker-compose up --build
```

### Data Not Persisting
Check the volume mount in `docker-compose.yml` and ensure the data directory is writable.

## Next Steps

- Read [DEVELOPMENT.md](DEVELOPMENT.md) to learn about extending TinyCloud
- Check [examples/](examples/) for more usage patterns
- Run the test suite: `pytest tests/`
- Explore the API documentation at `/docs`

## Support

For issues and questions:
- Check the logs: `docker-compose logs`
- Review the API docs: http://localhost:8080/docs
- See DEVELOPMENT.md for architecture details

Happy coding with TinyCloud! 🚀
