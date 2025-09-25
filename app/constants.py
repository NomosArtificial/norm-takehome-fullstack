"""
Constants for the Norm AI Legal Document Query API
"""

# API Configuration
API_TITLE = "Norm AI Legal Document Query API"
API_VERSION = "1.0.0"
API_DESCRIPTION = """
## Overview

AI-powered legal document query system that uses RAG (Retrieval-Augmented Generation)
to search and analyze Game of Thrones laws.

### Features
- **Semantic Search**: Uses OpenAI embeddings for intelligent document retrieval
- **Citation Tracking**: Returns relevant law citations with each query response
- **In-Memory Vector Store**: Fast queries using Qdrant vector database
- **GPT-4 Powered**: Leverages OpenAI's GPT-4 for natural language understanding

### Authentication

The API requires an OpenAI API key to be set as an environment variable:
```
OPENAI_API_KEY=your-api-key-here
```

### Usage Example

Query the API with natural language questions:
```
GET /query?q=What happens if someone steals from the Sept?
```

The API will return:
- The original query
- An AI-generated response based on the laws
- Citations from the relevant laws
"""

# Query Configuration
QUERY_MIN_LENGTH = 1
QUERY_MAX_LENGTH = 1000
QUERY_EXAMPLE = "What happens if someone steals from the Sept?"
TOP_K_DOCUMENTS = 3  # Number of most relevant documents to return

# CORS Configuration
ALLOWED_ORIGINS = ["http://localhost:3000", "http://localhost:3001", "*"]

# Server Configuration
DEFAULT_HOST = "0.0.0.0"
DEFAULT_PORT = 8000

# Environment Variables
ENV_OPENAI_KEY = "OPENAI_API_KEY"
DEFAULT_TEST_KEY = "test_key"

# Status Messages
STATUS_HEALTHY = "healthy"
STATUS_RUNNING = "running"
SERVICE_INITIALIZED = "QdrantService initialized"
SERVICE_NOT_INITIALIZED = "QdrantService not initialized"

# Error Messages
ERROR_EMPTY_QUERY = "Query string cannot be empty"
ERROR_SERVICE_NOT_INITIALIZED = "Service not initialized. Please try again later."
ERROR_NO_DOCUMENTS = "No documents were created from the PDF"
ERROR_PARSE_FAILED = "Failed to parse documents from PDF"
ERROR_QUERY_PROCESSING = "Failed to process query"
ERROR_INITIALIZATION = "Failed to initialize services"

# Log Messages
LOG_STARTUP = "Starting up FastAPI application..."
LOG_SHUTDOWN = "Shutting down FastAPI application..."
LOG_INIT_DOC_SERVICE = "Initializing DocumentService and parsing documents..."
LOG_INIT_QDRANT = "Initializing QdrantService..."
LOG_CONNECT_QDRANT = "Connecting to in-memory Qdrant..."
LOG_LOAD_DOCUMENTS = "Loading documents into vector store..."
LOG_STARTUP_COMPLETE = "Application startup complete - ready to serve requests"
LOG_API_KEY_WARNING = "OPENAI_API_KEY not set, using test mode"
LOG_DOCUMENTS_PARSED = "Successfully parsed {} documents"
LOG_QUERY_RECEIVED = "Received query: {}"
LOG_QUERY_PROCESSED = "Query processed successfully, returning {} citations"

# API Endpoints
ENDPOINT_ROOT = "/"
ENDPOINT_HEALTH = "/health"
ENDPOINT_QUERY = "/query"
ENDPOINT_DOCS = "/docs"
ENDPOINT_REDOC = "/redoc"
ENDPOINT_OPENAPI = "/openapi.json"