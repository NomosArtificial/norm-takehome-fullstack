# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview
This is a full-stack take-home exercise for Norm AI - an AI-powered legal document query system using Game of Thrones laws. It consists of a Python FastAPI backend with RAG (Retrieval-Augmented Generation) architecture and a Next.js frontend.

## Commands

### Frontend Development
```bash
cd frontend
pnpm dev           # Start development server
pnpm build         # Build for production
pnpm start         # Start production server
pnpm lint          # Run ESLint
pnpm format        # Format code with Prettier
pnpm format:check  # Check formatting
```

### Backend Development
```bash
# Docker-based deployment
docker build -t norm-app .
docker run -p 80:80 -e OPENAI_API_KEY=your_key norm-app
```

## Architecture

### Backend (Python FastAPI + RAG)
The backend implements a RAG pipeline with three main services:

1. **DocumentService** (`app/utils.py`): Handles PDF parsing and document extraction
2. **QdrantService** (`app/utils.py`): Manages vector embeddings and similarity search using in-memory Qdrant
3. **FastAPI App** (`app/main.py`): Exposes REST endpoints for querying

Key technologies:
- LlamaIndex for document indexing and retrieval
- OpenAI GPT-4 for language model
- Qdrant for vector storage
- Pydantic for data validation

### Frontend (Next.js + TypeScript)
The frontend uses Next.js App Router with:
- **Chakra UI v2** for component library
- **Tailwind CSS** for utility styling
- **TypeScript** with strict mode enabled
- **PNPM** as package manager

Component structure:
- `app/`: Next.js App Router pages
- `components/`: Reusable React components (HeaderNav, NavButton)

## Important Implementation Notes

### Backend Requirements
- **Environment**: Requires `OPENAI_API_KEY` environment variable
- **Dependencies**: LlamaIndex imports may need updating (check latest versions)
- **Missing**: `requirements.txt` needs to be created in root directory

### Frontend Patterns
- Uses hybrid styling: Chakra UI components + Tailwind utilities
- Client components use 'use client' directive
- NavButton uses enum-based icon mapping pattern

### Current Implementation Status
- Backend: Core services defined but not fully implemented
- Frontend: Basic layout and navigation complete, query interface needed
- Integration: API endpoints and frontend API calls not yet connected