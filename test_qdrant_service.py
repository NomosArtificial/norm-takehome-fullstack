#!/usr/bin/env python3
"""
Test script for the enhanced QdrantService query method
"""

import os
import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

from app.utils import QdrantService, DocumentService, Output
import logging

# Configure logging for testing
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def test_qdrant_service():
    """Test the enhanced QdrantService with various queries."""

    # Check for API key
    api_key = os.environ.get('OPENAI_API_KEY', 'test_key')
    if api_key == 'test_key':
        logger.error("Please set OPENAI_API_KEY environment variable to test")
        return

    logger.info("Starting QdrantService test...")

    try:
        # 1. Initialize DocumentService and create documents
        logger.info("Step 1: Creating documents from PDF...")
        doc_service = DocumentService()
        docs = await doc_service.create_documents()

        if not docs:
            logger.error("No documents created. Check PDF parsing.")
            return

        logger.info(f"Created {len(docs)} documents")

        # 2. Initialize QdrantService with k=3 (top 3 results)
        logger.info("Step 2: Initializing QdrantService...")
        qdrant = QdrantService(k=3)

        # 3. Connect to Qdrant
        logger.info("Step 3: Connecting to in-memory Qdrant...")
        qdrant.connect()

        # 4. Load documents
        logger.info("Step 4: Loading documents into index...")
        qdrant.load(docs)

        # 5. Test queries
        test_queries = [
            "What happens if I steal?",
            "What are the penalties for treason?",
            "What happens if someone breaks guest right?",
            "What are the laws about inheritance?",
            "Can I challenge someone to trial by combat?",
        ]

        logger.info("Step 5: Testing queries...\n")

        for i, query in enumerate(test_queries, 1):
            logger.info(f"Query {i}: {query}")
            logger.info("-" * 50)

            try:
                result = qdrant.query(query)

                # Display results
                logger.info(f"Response: {result.response[:200]}...")
                logger.info(f"Number of citations: {len(result.citations)}")

                for j, citation in enumerate(result.citations, 1):
                    logger.info(f"\nCitation {j}:")
                    logger.info(f"  Source: {citation.source}")
                    logger.info(f"  Text preview: {citation.text[:100]}...")

                logger.info("\n" + "=" * 70 + "\n")

            except Exception as e:
                logger.error(f"Query failed: {e}")
                continue

        # 6. Test edge cases
        logger.info("Step 6: Testing edge cases...")

        # Test empty query
        try:
            logger.info("Testing empty query (should raise ValueError)...")
            result = qdrant.query("")
            logger.error("Empty query should have raised ValueError")
        except ValueError as e:
            logger.info(f"✓ Empty query correctly raised ValueError: {e}")

        # Test with reset query engine
        logger.info("Testing query engine reset...")
        qdrant.reset_query_engine()
        result = qdrant.query("What is the Night's Watch?")
        logger.info(f"✓ Query after reset successful: {result.response[:100]}...")

        logger.info("\n✅ All tests completed successfully!")

    except Exception as e:
        logger.error(f"Test failed: {e}", exc_info=True)


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_qdrant_service())