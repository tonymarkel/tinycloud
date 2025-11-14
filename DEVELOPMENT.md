# TinyCloud Development Guide

## Project Structure

```
tinycloud/
├── src/
│   ├── main.py              # Application entry point
│   ├── config.py            # Configuration management
│   ├── core/
│   │   ├── router.py        # Route setup
│   │   ├── storage.py       # Storage manager
│   │   └── utils.py         # Common utilities
│   └── services/
│       ├── compute/         # Compute service emulator
│       ├── objectstorage/   # Object Storage emulator
│       ├── functions/       # Functions emulator
│       ├── blockstorage/    # Block Storage emulator
│       ├── streaming/       # Streaming emulator
│       ├── vault/           # Vault emulator
│       └── identity/        # Identity emulator
├── examples/                # Example scripts
├── tests/                   # Test suite
├── Dockerfile              # Docker configuration
└── docker-compose.yml      # Docker Compose configuration
```

## Development Setup

### Local Development

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

3. Run locally:
```bash
python src/main.py
```

The service will be available at `http://localhost:8080`

### Docker Development

Build and run with Docker:
```bash
docker build -t tinycloud .
docker run -p 8080:8080 tinycloud
```

Or use docker-compose:
```bash
docker-compose up
```

## Adding a New Service

To add a new OCI service emulator:

1. Create a new directory under `src/services/`
2. Create three files:
   - `models.py` - Pydantic models for requests/responses
   - `service.py` - Service implementation logic
   - `routes.py` - FastAPI route handlers

3. Register the service in `src/core/router.py`

### Example Service Structure

```python
# models.py
from pydantic import BaseModel

class CreateResourceDetails(BaseModel):
    name: str
    compartmentId: str

class Resource(BaseModel):
    id: str
    name: str
    compartmentId: str
    lifecycleState: str
    timeCreated: str

# service.py
from src.core.storage import storage_manager
from src.core.utils import generate_ocid, get_current_timestamp

class MyService:
    def __init__(self):
        self.service_name = "myservice"
    
    def create_resource(self, details):
        resource_id = generate_ocid("resource", "iad")
        resource = Resource(
            id=resource_id,
            name=details.name,
            compartmentId=details.compartmentId,
            lifecycleState="ACTIVE",
            timeCreated=get_current_timestamp()
        )
        storage_manager.put(self.service_name, "resources", resource_id, resource.model_dump())
        return resource

myservice = MyService()

# routes.py
from fastapi import APIRouter, HTTPException

router = APIRouter()

@router.post("/resources")
async def create_resource(details: CreateResourceDetails):
    return myservice.create_resource(details)
```

## Testing

Run the test suite:
```bash
# Start TinyCloud first
docker-compose up -d

# Run tests
pytest tests/ -v
```

## API Documentation

Once running, view the auto-generated API documentation at:
- Swagger UI: `http://localhost:8080/docs`
- ReDoc: `http://localhost:8080/redoc`

## Storage

TinyCloud uses in-memory storage with optional persistence to disk:
- Data is stored in JSON format
- Default location: `/tmp/tinycloud/tinycloud.json`
- Configure with `TINYCLOUD_DATA_DIR` environment variable

## Configuration

Environment variables:
- `TINYCLOUD_PORT` - Port to run on (default: 8080)
- `TINYCLOUD_HOST` - Host to bind to (default: 0.0.0.0)
- `TINYCLOUD_DATA_DIR` - Data directory (default: /tmp/tinycloud)
- `TINYCLOUD_LOG_LEVEL` - Logging level (default: INFO)

## Tips

- Use the storage manager for all data persistence
- Generate OCIDs with `generate_ocid(resource_type, region)`
- Use ISO 8601 timestamps with `get_current_timestamp()`
- Follow OCI API patterns for consistency
- Add proper error handling and validation

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## Debugging

View logs:
```bash
docker-compose logs -f
```

Access container:
```bash
docker-compose exec tinycloud /bin/bash
```

Check data persistence:
```bash
cat /tmp/tinycloud/tinycloud.json
```
