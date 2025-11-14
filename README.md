# TinyCloud - Local OCI Emulator

> **LocalStack for Oracle Cloud Infrastructure (OCI)**

A locally emulated version of Oracle Cloud Infrastructure (OCI) that runs in a containerized environment on your laptop. Perfect for development, testing, and learning OCI without cloud costs or internet connectivity.

## 🎯 What is TinyCloud?

TinyCloud is to **Oracle Cloud (OCI)** what **LocalStack** is to **AWS**. It's a fully functional local cloud environment that emulates OCI services, allowing you to:

- 💰 **Develop without costs** - No cloud charges for testing
- 🚀 **Test locally** - No internet required
- ⚡ **Faster development** - Instant feedback loops
- 🔒 **Privacy** - Your data never leaves your machine
- 🎓 **Learn OCI** - Safe environment for experimentation

## ✨ Features

TinyCloud emulates the following OCI services:

- **Compute** (like EC2) - Virtual machine instance management
- **Functions** (like Lambda) - Serverless function execution
- **Block Storage** (like EBS) - Block volume management
- **Object Storage** (like S3) - Object and bucket storage
- **Streaming** (like SQS) - Message streaming service
- **Vault** (like KMS/Secrets Manager) - Secrets and key management
- **Identity Domains** (like IAM) - Authentication and authorization

## Quick Start

### Option 1: Run Locally (Recommended)

```bash
./start-local.sh
```

The emulator will be available at `http://localhost:8080`

### Option 2: Using Docker Compose

```bash
docker-compose up
```

### Option 3: Using Docker

```bash
docker build -t tinycloud .
docker run -p 8080:8080 tinycloud
```

### Manual Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run TinyCloud
export PYTHONPATH=$(pwd)
python src/main.py
```

## Configuration

TinyCloud can be configured using environment variables:

- `TINYCLOUD_PORT` - Port to run the service on (default: 8080)
- `TINYCLOUD_HOST` - Host to bind to (default: 0.0.0.0)
- `TINYCLOUD_DATA_DIR` - Directory for persistent data (default: /tmp/tinycloud)
- `TINYCLOUD_LOG_LEVEL` - Logging level (default: INFO)

## Supported OCI SDK Operations

### Compute Service
- Create/List/Get/Terminate instances
- Start/Stop/Reboot instances
- List shapes and images

### Object Storage Service
- Create/List/Delete buckets
- Put/Get/Delete objects
- List objects with pagination

### Functions Service
- Create/List/Delete applications
- Create/List/Delete functions
- Invoke functions

### Block Storage Service
- Create/List/Delete volumes
- Attach/Detach volumes to instances

### Streaming Service
- Create/List/Delete streams
- Put/Get messages

### Vault Service
- Create/List/Delete vaults
- Create/List/Delete secrets
- Get secret values

### Identity Domains Service
- Create/List users
- Create/List groups
- Manage policies

## Using with OCI SDK

```python
import oci

# Configure the SDK to use TinyCloud
config = {
    "user": "ocid1.user.oc1..test",
    "key_file": "~/.oci/oci_api_key.pem",
    "fingerprint": "test",
    "tenancy": "ocid1.tenancy.oc1..test",
    "region": "us-ashburn-1"
}

# Override endpoint
compute_client = oci.core.ComputeClient(config)
compute_client.base_client.endpoint = "http://localhost:8080"

# Use the client normally
instances = compute_client.list_instances(compartment_id="ocid1.compartment.oc1..test")
```

## Architecture

TinyCloud is built with:
- FastAPI for the REST API framework
- In-memory storage with optional persistence
- Service-based architecture for easy extension
- Docker for containerization

## Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run locally
python src/main.py

# Run tests
pytest tests/
```

## License

MIT License
