from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.utils import Output, QdrantService, DocumentService
from app.constants import (
    API_TITLE, API_VERSION, QUERY_MIN_LENGTH, QUERY_MAX_LENGTH, QUERY_EXAMPLE, TOP_K_DOCUMENTS,
    ALLOWED_ORIGINS, DEFAULT_HOST, DEFAULT_PORT,
    ENV_OPENAI_KEY, DEFAULT_TEST_KEY,
    STATUS_HEALTHY, STATUS_RUNNING, SERVICE_INITIALIZED, SERVICE_NOT_INITIALIZED,
    ERROR_EMPTY_QUERY, ERROR_SERVICE_NOT_INITIALIZED, ERROR_NO_DOCUMENTS,
    ERROR_PARSE_FAILED, ERROR_QUERY_PROCESSING, ERROR_INITIALIZATION,
    LOG_STARTUP, LOG_SHUTDOWN, LOG_INIT_DOC_SERVICE, LOG_INIT_QDRANT,
    LOG_CONNECT_QDRANT, LOG_LOAD_DOCUMENTS, LOG_STARTUP_COMPLETE,
    LOG_API_KEY_WARNING, LOG_DOCUMENTS_PARSED, LOG_QUERY_RECEIVED, LOG_QUERY_PROCESSED
)
from contextlib import asynccontextmanager
import logging
import os
from typing import Optional
from pydantic import BaseModel, Field

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
class HealthResponse(BaseModel):
    """Health check response model"""
    status: str = Field(..., description="Current health status of the API", example=STATUS_HEALTHY)
    service: str = Field(..., description="Status of internal services", example=SERVICE_INITIALIZED)
    api_key_configured: bool = Field(..., description="Whether OpenAI API key is configured", example=True)

class RootResponse(BaseModel):
    """Root endpoint response model"""
    message: str = Field(..., description="API description")
    status: str = Field(..., description="Current API status", example=STATUS_RUNNING)
    endpoints: dict = Field(..., description="Available API endpoints")

class QueryRequest(BaseModel):
    """Query request model"""
    q: str = Field(
        ...,
        description="The legal question to search for in the Game of Thrones laws",
        min_length=QUERY_MIN_LENGTH,
        max_length=QUERY_MAX_LENGTH,
        example=QUERY_EXAMPLE
    )


class ErrorResponse(BaseModel):
    """Error response model"""
    detail: str = Field(..., description="Error message describing what went wrong")

# Global variable to store the QdrantService instance
qdrant_service: Optional[QdrantService] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager to initialize services on startup and cleanup on shutdown.
    """
    global qdrant_service

    logger.info(LOG_STARTUP)

    try:
        # Check for API key
        api_key = os.environ.get(ENV_OPENAI_KEY, DEFAULT_TEST_KEY)
        if api_key == DEFAULT_TEST_KEY:
            logger.warning(LOG_API_KEY_WARNING)

        # Initialize DocumentService and create documents
        logger.info(LOG_INIT_DOC_SERVICE)
        doc_service = DocumentService()
        documents = await doc_service.create_documents()

        if not documents:
            logger.error(ERROR_NO_DOCUMENTS)
            raise RuntimeError(ERROR_PARSE_FAILED)

        logger.info(LOG_DOCUMENTS_PARSED.format(len(documents)))

        # Initialize QdrantService
        logger.info(LOG_INIT_QDRANT)
        qdrant_service = QdrantService(k=TOP_K_DOCUMENTS)

        # Connect to Qdrant
        logger.info(LOG_CONNECT_QDRANT)
        qdrant_service.connect()

        # Load documents into Qdrant
        logger.info(LOG_LOAD_DOCUMENTS)
        qdrant_service.load(documents)

        logger.info(LOG_STARTUP_COMPLETE)

    except Exception as e:
        logger.error(f"{ERROR_INITIALIZATION}: {e}")
        # Re-raise the exception to prevent the app from starting with broken services
        raise

    yield  # Application runs here

    # Cleanup on shutdown
    logger.info(LOG_SHUTDOWN)
    qdrant_service = None


# API Tags for grouping endpoints
tags_metadata = [
    {
        "name": "Health",
        "description": "Health check and status endpoints",
    },
    {
        "name": "Query",
        "description": "Query endpoints for searching legal documents using AI-powered semantic search",
    },
    {
        "name": "Default",
        "description": "Default API information endpoints",
    }
]

# Initialize FastAPI with lifespan handler
app = FastAPI(
    title=API_TITLE,
    description="""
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
    """,
    version=API_VERSION,
    lifespan=lifespan,
    openapi_tags=tags_metadata,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Configure CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get(
    "/",
    response_model=RootResponse,
    tags=["Default"],
    summary="API Information",
    description="Get information about the API and available endpoints",
    responses={
        200: {
            "description": "API information returned successfully",
            "content": {
                "application/json": {
                    "example": {
                        "message": "Norm AI Legal Document Query API",
                        "status": "running",
                        "endpoints": {
                            "query": "/query?q=your_question_here",
                            "health": "/health",
                            "docs": "/docs",
                            "redoc": "/redoc"
                        }
                    }
                }
            }
        }
    }
)
async def root() -> RootResponse:
    """
    Root endpoint providing API information and available endpoints.

    Returns basic API metadata and a list of available endpoints.
    """
    return RootResponse(
        message="Norm AI Legal Document Query API",
        status="running",
        endpoints={
            "query": "/query?q=your_question_here",
            "health": "/health",
            "docs": "/docs",
            "redoc": "/redoc",
            "openapi": "/openapi.json"
        }
    )


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["Health"],
    summary="Health Check",
    description="Check the health status of the API and its services",
    responses={
        200: {
            "description": "API is healthy and operational",
            "model": HealthResponse
        },
        503: {
            "description": "Service unavailable - QdrantService not initialized",
            "model": ErrorResponse,
            "content": {
                "application/json": {
                    "example": {"detail": "QdrantService not initialized"}
                }
            }
        }
    }
)
async def health_check() -> HealthResponse:
    """
    Health check endpoint to verify that all services are operational.

    Checks:
    - QdrantService initialization status
    - OpenAI API key configuration

    Returns:
        HealthResponse with current service status

    Raises:
        HTTPException(503): If QdrantService is not initialized
    """
    if qdrant_service is None:
        raise HTTPException(status_code=503, detail=SERVICE_NOT_INITIALIZED)

    return HealthResponse(
        status=STATUS_HEALTHY,
        service=SERVICE_INITIALIZED,
        api_key_configured=os.environ.get(ENV_OPENAI_KEY, DEFAULT_TEST_KEY) != DEFAULT_TEST_KEY
    )


@app.get(
    "/query",
    response_model=Output,
    tags=["Query"],
    summary="Query Legal Documents",
    description="Search through Game of Thrones laws using natural language questions",
    responses={
        200: {
            "description": "Query processed successfully",
            "content": {
                "application/json": {
                    "example": {
                        "query": "What happens if someone steals from the Sept?",
                        "response": "According to the laws, stealing from the Sept is considered a grave offense...",
                        "citations": [
                            {
                                "source": "Law 7: Theft from Religious Sites",
                                "text": "Anyone who steals from the Sept shall be punished..."
                            }
                        ]
                    }
                }
            }
        },
        400: {
            "description": "Invalid query - empty or malformed",
            "model": ErrorResponse
        },
        503: {
            "description": "Service unavailable",
            "model": ErrorResponse
        },
        500: {
            "description": "Internal server error during query processing",
            "model": ErrorResponse
        }
    }
)
async def query_documents(
    q: str = Query(
        ...,
        description="The legal question to search for in the Game of Thrones laws. Ask natural language questions about laws, punishments, rights, and legal procedures.",
        example="What happens if someone steals from the Sept?",
        alias="q",
        min_length=1,
        max_length=1000
    )
) -> Output:
    """
    Query the Game of Thrones legal documents using natural language.

    This endpoint uses RAG (Retrieval-Augmented Generation) to:
    1. Convert your question into embeddings
    2. Search for relevant laws in the vector database
    3. Generate a contextual response using GPT-4
    4. Return citations from the actual laws

    Args:
        q: Natural language question about Game of Thrones laws

    Returns:
        Output containing:
        - query: Your original question
        - response: AI-generated answer based on the laws
        - citations: Relevant law excerpts that support the answer

    Raises:
        HTTPException(400): If query is empty or invalid
        HTTPException(503): If services are not initialized
        HTTPException(500): If query processing fails
    """
    if qdrant_service is None:
        logger.error(SERVICE_NOT_INITIALIZED)
        raise HTTPException(
            status_code=503,
            detail=ERROR_SERVICE_NOT_INITIALIZED
        )

    if not q or not q.strip():
        raise HTTPException(
            status_code=400,
            detail=ERROR_EMPTY_QUERY
        )

    try:
        logger.info(LOG_QUERY_RECEIVED.format(q))

        # Process the query using QdrantService
        result = qdrant_service.query(q)

        logger.info(LOG_QUERY_PROCESSED.format(len(result.citations)))

        return result

    except ValueError as e:
        logger.error(f"Invalid query: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"{ERROR_QUERY_PROCESSING}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"{ERROR_QUERY_PROCESSING}: {str(e)}"
        )




if __name__ == "__main__":
    import uvicorn

    # Run the application with uvicorn when executed directly
    uvicorn.run(
        "app.main:app",
        host=DEFAULT_HOST,
        port=DEFAULT_PORT,
        reload=True,
        log_level="info"
    )