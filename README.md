# Norm AI Legal Document Query System

A full-stack AI-powered legal document query system that uses RAG (Retrieval-Augmented Generation) to answer questions about Game of Thrones laws.

## Features

- **RAG-based Query System**: Uses LlamaIndex and OpenAI GPT-4 for intelligent document retrieval and response generation
- **Vector Search**: Qdrant in-memory vector database for semantic similarity search
- **Citation Tracking**: Returns relevant law citations with each response
- **REST API**: FastAPI backend with automatic Swagger documentation
- **Modern Frontend**: Next.js 14 with TypeScript, Chakra UI, and Redux Toolkit
- **Search History**: Track and revisit previous queries
- **Containerized**: Docker and Docker Compose support for easy deployment
- **Async Architecture**: Fully async implementation for optimal performance

## Prerequisites

- Python 3.11+
- OpenAI API Key
- Docker and Docker Compose (optional, for containerized deployment)

## Quick Start

### 1. Clone the repository
```bash
git clone <repository-url>
cd norm-takehome-fullstack
```

### 2. Set up environment variables

Create a `.env` file from the example template:
```bash
cp .env.example .env
```

Then edit the `.env` file and add your OpenAI API key:
```bash
# Open .env in your editor and add:
OPENAI_API_KEY=your-actual-api-key-here
```

**Important**: The `.env` file is required for all deployment methods.

### 3. Run the application

#### Option A: Docker Compose (Recommended)
```bash
# Ensure your .env file is configured with your OpenAI API key
# Docker Compose will automatically load the .env file

# Start the application
docker-compose up --build

# The API will be available at http://localhost:8000
# Swagger docs at http://localhost:8000/docs
```

#### Option B: Local Development
```bash
# Ensure your .env file is configured with your OpenAI API key
# The application will automatically load it using python-dotenv

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application (will load .env automatically)
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### Option C: Docker (Manual)
```bash
# Build the Docker image
docker build -t norm-app .

# Run the container with environment file
docker run -p 8000:80 --env-file .env norm-app

# Or pass the API key directly
docker run -p 8000:80 -e OPENAI_API_KEY=your-actual-key norm-app
```

## API Usage

Once running, the API will be available at `http://localhost:8000`

### Interactive API Documentation

The API includes built-in interactive documentation powered by Swagger UI:

1. **Access Swagger UI**: Navigate to `http://localhost:8000/docs`
2. **Try API Endpoints**: Click on any endpoint to expand it, then click "Try it out"
3. **Execute Requests**: Fill in parameters and click "Execute" to send requests directly from the browser
4. **View Responses**: See real-time responses, status codes, and response schemas

Alternative documentation is also available via ReDoc at `http://localhost:8000/redoc`

### Endpoints

- **GET `/`** - API information and available endpoints
- **GET `/health`** - Health check endpoint with service status
- **GET `/docs`** - Interactive Swagger UI documentation
- **GET `/redoc`** - Alternative API documentation (ReDoc)
- **GET `/query`** - Query the legal documents with natural language

### Example Query

Using curl:
```bash
curl "http://localhost:8000/query?q=What%20happens%20if%20I%20steal?"
```

Or via Swagger UI:
1. Go to `http://localhost:8000/docs`
2. Click on `/query` endpoint
3. Click "Try it out"
4. Enter your question in the `q` parameter
5. Click "Execute"

Response:
```json
{
  "query": "What happens if I steal?",
  "response": "If you steal, you may face severe punishments such as losing a finger or a hand...",
  "citations": [
    {
      "source": "Law 6: Thievery",
      "text": "6. Thievery6.1. It is customary for a thief to be punished..."
    },
    {
      "source": "Law 10: Watch",
      "text": "10. Watch10.1. An alternative for most punishments is joining..."
    }
  ]
}
```

## Architecture

### Backend Components

1. **DocumentService**: Parses PDF documents using two-phase XML parsing with OpenAI
2. **QdrantService**: Manages vector embeddings and similarity search with CitationQueryEngine
3. **FastAPI Application**: Async REST API with automatic startup initialization

### Technology Stack

#### Backend
- **FastAPI** - High-performance async web framework
- **LlamaIndex** - Document indexing and RAG pipeline
- **OpenAI GPT-4** - Language model for query processing
- **Qdrant** - In-memory vector database for semantic search
- **Pydantic** - Data validation and serialization
- **Python 3.11+** - Modern Python with type hints

#### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type-safe development
- **Chakra UI v2** - Component library
- **Tailwind CSS** - Utility-first styling
- **Redux Toolkit** - State management
- **PNPM** - Fast, disk space efficient package manager

## Development

### Testing
```bash
# Test the query service
python test_qdrant_service.py

# Test document parsing
python test_document_parsing.py
```

### API Documentation
When the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Configuration

### Environment Variables

Create a `.env` file in the root directory:
```env
OPENAI_API_KEY=your-openai-api-key-here
```

### Service Configuration

- **k parameter**: Number of similar documents to return (default: 3)
  - Configured via `TOP_K_DOCUMENTS` constant in `app/constants.py`
  - Used in `app/main.py`: `QdrantService(k=TOP_K_DOCUMENTS)`

## Frontend Application

The frontend is a modern Next.js application located in the `/frontend` directory.

### Quick Start
```bash
cd frontend
pnpm install
pnpm dev
```

Visit http://localhost:3000 to access the UI. See `/frontend/README.md` for detailed setup instructions.

## Troubleshooting

### Port Already in Use
If port 8000 is already in use, you can run on a different port:
```bash
# For local development
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001

# For Docker Compose, modify docker-compose.yml:
# Change ports from "8000:80" to "8001:80"
```

### OpenAI API Key Issues
Ensure your API key is correctly set:
```bash
# Check if key is set
echo $OPENAI_API_KEY

# Set the key for current session
export OPENAI_API_KEY="your-api-key-here"

# Or add to .env file
echo "OPENAI_API_KEY=your-api-key-here" > .env
```

### Docker Build Issues
If you encounter build issues:
```bash
# Clean up Docker resources
docker system prune -a

# Rebuild without cache
docker-compose build --no-cache

# Check Docker logs
docker-compose logs -f
```

### Async/Await Issues
The application uses fully async architecture. If you encounter event loop issues:
- Ensure you're using Python 3.11+
- The application automatically handles async contexts