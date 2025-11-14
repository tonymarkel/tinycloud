# TinyCloud Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Client                               │
│  (OCI SDK, REST API, curl, etc.)                            │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ HTTP/REST
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Application                        │
│  ┌───────────────────────────────────────────────────────┐  │
│  │              Main Router (main.py)                     │  │
│  │  - Health Check                                        │  │
│  │  - Global Exception Handling                           │  │
│  │  - Route Setup                                         │  │
│  └────────────────────┬──────────────────────────────────┘  │
│                       │                                      │
│  ┌────────────────────▼──────────────────────────────────┐  │
│  │           Core Router (core/router.py)                │  │
│  │  Routes requests to appropriate service emulators     │  │
│  └─┬───────────┬────────────┬───────────┬────────────┬──┘  │
│    │           │            │           │            │      │
├────┼───────────┼────────────┼───────────┼────────────┼─────┤
│    │           │            │           │            │      │
│  ┌─▼──┐  ┌────▼───┐  ┌─────▼────┐  ┌──▼────┐  ┌────▼───┐  │
│  │Comp│  │Object  │  │Functions │  │Block  │  │Stream  │  │
│  │ute │  │Storage │  │          │  │Storage│  │-ing    │  │
│  └─┬──┘  └────┬───┘  └─────┬────┘  └──┬────┘  └────┬───┘  │
│    │          │            │           │            │      │
│  ┌─▼─────┐  ┌▼──────┐  ┌──▼──────┐  ┌▼───────┐  ┌─▼────┐  │
│  │Vault  │  │Identity│  │  ...    │  │  ...   │  │ ...  │  │
│  └───┬───┘  └───┬────┘  └─────────┘  └────────┘  └──────┘  │
│      │          │                                            │
│      └──────────┼────────────────────────────────────────┐  │
│                 │                                         │  │
│  ┌──────────────▼────────────────────────────────────┐   │  │
│  │          Storage Manager (core/storage.py)        │   │  │
│  │  - In-memory storage with persistence             │   │  │
│  │  - Thread-safe operations                         │   │  │
│  │  - JSON persistence to disk                       │   │  │
│  └───────────────────┬────────────────────────────────┘   │  │
└────────────────────────┼──────────────────────────────────┘  │
                         │                                      │
                         ▼                                      │
           ┌─────────────────────────────┐                     │
           │  File System Storage         │                     │
           │  /tmp/tinycloud/            │                     │
           │  - tinycloud.json (metadata)│                     │
           │  - objectstorage/ (files)   │                     │
           └─────────────────────────────┘                     │
```

## Service Emulators

### 1. Compute Service (like EC2)
**Path**: `/20160918`
- Launch/terminate instances
- Instance lifecycle (start/stop/reboot)
- List shapes and images
- Instance metadata

### 2. Object Storage (like S3)
**Path**: `/n/{namespace}`
- Create/delete buckets
- Upload/download/delete objects
- List objects with pagination
- Object metadata and ETags

### 3. Functions (like Lambda)
**Path**: `/20181201`
- Create/delete applications
- Create/delete functions
- Invoke functions (mocked execution)
- Function configuration

### 4. Block Storage (like EBS)
**Path**: `/20160918`
- Create/delete volumes
- Attach/detach volumes to instances
- Volume lifecycle management
- Volume performance tiers

### 5. Streaming (like SQS/Kinesis)
**Path**: `/20180418`
- Create/delete streams
- Put messages to streams
- Get messages with cursor-based pagination
- Message retention

### 6. Vault (like KMS/Secrets Manager)
**Path**: `/20180608`
- Create/delete vaults
- Create/delete secrets
- Retrieve secret values
- Secret versioning

### 7. Identity (like IAM)
**Path**: `/20160918`
- Create/delete users
- Create/delete groups
- User-group memberships
- Policy management

## Data Flow

```
Request Flow:
Client → FastAPI → Router → Service → Storage Manager → Persistence

Response Flow:
Persistence → Storage Manager → Service → Router → FastAPI → Client
```

## Key Components

### Storage Manager
- **Location**: `src/core/storage.py`
- **Purpose**: Central data store for all services
- **Features**:
  - Thread-safe in-memory storage
  - JSON persistence to disk
  - CRUD operations for all resource types
  - Filtering and querying

### Service Pattern
Each service follows this structure:
```
services/
├── <service_name>/
│   ├── models.py    # Pydantic models for validation
│   ├── service.py   # Business logic
│   └── routes.py    # FastAPI route handlers
```

### Utilities
- **OCID Generation**: Mock Oracle Cloud IDs
- **Timestamps**: ISO 8601 format
- **ETags**: For object storage operations

## Deployment

### Docker Container
```
docker build -t tinycloud .
docker run -p 8080:8080 tinycloud
```

### Docker Compose
```
docker-compose up -d
```

### Local Development
```
python src/main.py
```

## Configuration

Environment variables:
- `TINYCLOUD_PORT`: Server port (default: 8080)
- `TINYCLOUD_HOST`: Server host (default: 0.0.0.0)
- `TINYCLOUD_DATA_DIR`: Data directory (default: /tmp/tinycloud)
- `TINYCLOUD_LOG_LEVEL`: Logging level (default: INFO)

## Persistence

### Storage Structure
```json
{
  "compute": {
    "instances": {},
    "images": {},
    "shapes": {}
  },
  "objectstorage": {
    "buckets": {},
    "objects": {}
  },
  "functions": {
    "applications": {},
    "functions": {}
  },
  "blockstorage": {
    "volumes": {},
    "attachments": {}
  },
  "streaming": {
    "streams": {},
    "messages": {}
  },
  "vault": {
    "vaults": {},
    "secrets": {}
  },
  "identity": {
    "users": {},
    "groups": {},
    "policies": {},
    "memberships": {}
  }
}
```

## Extensibility

To add a new service:
1. Create service directory with models, service, and routes files
2. Implement service logic using storage manager
3. Register routes in `core/router.py`
4. Add to documentation

## Testing

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src

# Run specific test
pytest tests/test_services.py::test_compute_service
```

## Limitations

- **No Authentication**: Simplified for local development
- **Mock Execution**: Functions don't actually execute containers
- **In-Memory**: Primary storage is in-memory (with persistence)
- **Single Instance**: Not designed for distributed deployment
- **Simplified APIs**: Not all OCI API features are implemented

## Future Enhancements

- [ ] Add more OCI service emulators
- [ ] Implement OCI signature authentication
- [ ] Add WebSocket support for streaming
- [ ] Container execution for Functions service
- [ ] Distributed storage backend
- [ ] Web UI for management
- [ ] Import/export capabilities
- [ ] Multi-tenancy support

## Performance

- Handles thousands of API calls per second
- In-memory operations are very fast
- Disk persistence is async and non-blocking
- Suitable for development and testing workloads

## Security Notes

⚠️ **TinyCloud is for LOCAL DEVELOPMENT ONLY**

- No authentication/authorization
- No encryption at rest
- No network security
- Not suitable for production
- Do not expose to the internet

## Comparison with LocalStack

| Feature | TinyCloud | LocalStack |
|---------|-----------|------------|
| Cloud Provider | Oracle (OCI) | AWS |
| Services | 7 core services | 80+ services |
| Storage | In-memory + JSON | Multiple backends |
| License | MIT | Apache 2.0 |
| Language | Python/FastAPI | Python |
| Maturity | New | Mature |
