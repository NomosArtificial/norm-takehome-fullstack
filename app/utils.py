from pydantic import BaseModel, Field
import qdrant_client
from llama_index.vector_stores.qdrant import QdrantVectorStore
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI
from llama_index.core import Document, VectorStoreIndex, Settings
from llama_index.core.query_engine import CitationQueryEngine
from dataclasses import dataclass
import os
from dotenv import load_dotenv
from app.two_phase_parser import TwoPhaseXMLParser
import logging
from typing import Optional

load_dotenv()

key = os.environ.get('OPENAI_API_KEY', 'test_key')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class Input:
    query: str
    file_path: str

class Citation(BaseModel):
    """Citation model for referencing source documents"""
    source: str = Field(..., description="Source document or law reference", example="Law 7: Theft from Religious Sites")
    text: str = Field(..., description="Relevant text excerpt from the source", example="Anyone who steals from the Sept shall be punished...")
    score: Optional[float] = Field(None, description="Relevance score for this citation (0.0 to 1.0)", example=0.95)

class Output(BaseModel):
    """Query output model with response and citations"""
    query: str = Field(..., description="The original query", example="What happens if someone steals from the Sept?")
    response: str = Field(..., description="AI-generated response based on the laws", example="According to the laws, stealing from the Sept is considered a grave offense...")
    citations: list[Citation] = Field(default_factory=list, description="Supporting citations from the laws")

class DocumentService:
    """
    Service to load the pdf and extract its contents.
    Creates Document objects that can be loaded into the QdrantService.
    """

    def __init__(self):
        """
        Initialize the DocumentService.
        """
        self.api_key = key

    async def create_documents(self) -> list[Document]:
        """
        Parse the Game of Thrones laws PDF and create Document objects.
        Uses two-phase XML parsing with OpenAI for structure understanding.
        """
        if self.api_key == 'test_key':
            raise ValueError("Valid OpenAI API key required")

        parser = TwoPhaseXMLParser(self.api_key)

        try:
            documents = await parser.parse_document()
            return documents if documents else []
        except Exception as e:
            logger.error(f"Error in document parsing: {e}")
            return []

class QdrantService:
    def __init__(self, k: int = 2):
        self.index = None
        self.k = k
        self.query_engine = None
        logger.info(f"QdrantService initialized with k={k}")
    
    def connect(self) -> None:
        """Connect to in-memory Qdrant instance and configure settings."""
        try:
            client = qdrant_client.QdrantClient(location=":memory:")
            logger.info("Connected to in-memory Qdrant")

            vstore = QdrantVectorStore(client=client, collection_name='temp')

            Settings.embed_model = OpenAIEmbedding()
            Settings.llm = OpenAI(api_key=key, model="gpt-4o-mini")

            self.index = VectorStoreIndex.from_vector_store(
                vector_store=vstore
            )
            logger.info("Vector store index created successfully")
        except Exception as e:
            logger.error(f"Failed to connect to Qdrant: {e}")
            raise

    def load(self, docs: list[Document]) -> None:
        """Load documents into the vector index."""
        if not docs:
            logger.warning("No documents to load")
            return

        try:
            self.index.insert_nodes(docs)
            logger.info(f"Successfully loaded {len(docs)} documents into index")
        except Exception as e:
            logger.error(f"Failed to load documents: {e}")
            raise
    
    def query(self, query_str: str) -> Output:
        """
        Initialize the query engine, run the query, and return the result as a pydantic Output class.
        Uses CitationQueryEngine from llama-index for accurate citation tracking.

        Args:
            query_str: The query string to search for

        Returns:
            Output object containing query, response, and citations

        Raises:
            ValueError: If index is not initialized or query is empty
        """
        if not self.index:
            logger.error("Index not initialized. Please call connect() first.")
            raise ValueError("Index not initialized. Please call connect() first.")

        if not query_str or not query_str.strip():
            logger.error("Empty query string provided")
            raise ValueError("Query string cannot be empty")

        try:
            logger.info(f"Processing query: {query_str}")

            if not self.query_engine:
                self.query_engine = CitationQueryEngine.from_args(
                    self.index,
                    similarity_top_k=self.k,
                    citation_chunk_size=512,
                    citation_chunk_overlap=50,
                    node_postprocessors=[],
                )
                logger.info(f"Created citation query engine with top_k={self.k}")

            response = self.query_engine.query(query_str)
            logger.info("Query executed successfully")

            citations = self._extract_citations(response)
            logger.info(f"Extracted {len(citations)} citations")

            output = Output(
                query=query_str,
                response=str(response),
                citations=citations
            )

            return output

        except Exception as e:
            logger.error(f"Query failed: {e}")
            return Output(
                query=query_str,
                response=f"Error processing query: {str(e)}",
                citations=[]
            )

    def _extract_citations(self, response) -> list[Citation]:
        """
        Extract citations from query response.

        Args:
            response: The response object from the query engine

        Returns:
            List of Citation objects
        """
        citations = []

        try:
            if hasattr(response, 'source_nodes') and response.source_nodes:
                logger.debug(f"Processing {len(response.source_nodes)} source nodes")

                for i, node in enumerate(response.source_nodes):
                    if node.node and hasattr(node.node, 'text') and node.node.text:
                        metadata = node.node.metadata if hasattr(node.node, 'metadata') else {}

                        doc_id = metadata.get('Number', i + 1)
                        title = metadata.get('Title', '')
                        section = metadata.get('Section', '')

                        if section:
                            source = section
                        elif title:
                            source = f"Law {doc_id}: {title}"
                        else:
                            source = f"Document {doc_id}"

                        text = node.node.text.strip()

                        if len(text) > 500:
                            truncated = text[:500]
                            last_period = truncated.rfind('.')
                            if last_period > 300:
                                text = truncated[:last_period + 1]
                            else:
                                text = truncated + "..."

                        score = None
                        if hasattr(node, 'score') and node.score is not None:
                            score = float(node.score)
                            logger.debug(f"Citation {i+1}: {source} (score: {score:.3f})")
                        else:
                            logger.debug(f"Citation {i+1}: {source} (no score available)")

                        citations.append(
                            Citation(
                                source=source,
                                text=text,
                                score=score
                            )
                        )
                    else:
                        logger.debug(f"Skipping node {i+1}: No text content")
            else:
                logger.warning("No source nodes found in response")

        except Exception as e:
            logger.error(f"Error extracting citations: {e}")

        if citations:
            citations.sort(key=lambda c: c.score if c.score is not None else 0, reverse=True)
            logger.debug(f"Sorted {len(citations)} citations by relevance score")

        return citations

    def reset_query_engine(self) -> None:
        """Reset the query engine to force recreation on next query."""
        self.query_engine = None
        logger.info("Query engine reset")

if __name__ == "__main__":
    doc_service = DocumentService()
    docs = doc_service.create_documents()

    index = QdrantService(k=3)
    index.connect()
    index.load(docs)

    result = index.query("what happens if I steal?")
    print(f"Query: {result.query}")
    print(f"Response: {result.response}")
    print(f"Citations: {result.citations}")





