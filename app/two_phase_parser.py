"""
Two-Phase XML-based Document Parser using LangChain
Phase 1: Identify document structure (sections/headers)
Phase 2: Extract content based on identified structure
"""

from langchain_community.document_loaders import PyPDFLoader
from langchain_openai import ChatOpenAI
from langchain.output_parsers import XMLOutputParser
from llama_index.core import Document
from jinja2 import Template, FileSystemLoader, Environment, TemplateError
from typing import List, Optional
import os
import re
import xml.etree.ElementTree as ET
import asyncio
from pathlib import Path
import logging
from functools import wraps
from bs4 import BeautifulSoup


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Timeout constants (in seconds)
LLM_REQUEST_TIMEOUT = 120  # Timeout for OpenAI API calls
PHASE1_ASYNC_TIMEOUT = 60  # Async timeout for Phase 1
PHASE2_ASYNC_TIMEOUT = 180  # Async timeout for Phase 2 (longer due to more content)


def async_timeout(seconds: int = 30):
    """Decorator to add timeout to async functions"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                return await asyncio.wait_for(func(*args, **kwargs), timeout=seconds)
            except asyncio.TimeoutError:
                logger.error(f"{func.__name__} timed out after {seconds} seconds")
                raise
        return wrapper
    return decorator


class TwoPhaseXMLParser:
    """
    Generic two-phase document parser that:
    1. First identifies the structure (XML headers/sections)
    2. Then extracts content based on the identified structure

    This parser is document-agnostic and can handle various types of structured documents:
    - Legal documents (laws, regulations, contracts)
    - Technical documentation (specifications, manuals)
    - Policy documents (procedures, guidelines)
    - Regulatory documents (compliance rules, standards)
    """

    def __init__(self, openai_api_key: str, document_type: str = "auto"):
        """
        Initialize the parser.

        Args:
            openai_api_key: OpenAI API key for LLM access
            document_type: Type of document ("legal", "technical", "policy", "regulatory", "auto")
                         If "auto", the parser will attempt to detect the type
        """
        if not openai_api_key:
            raise ValueError("OpenAI API key is required")

        self.api_key = openai_api_key
        self.document_type = document_type

        try:
            self.llm = ChatOpenAI(
                api_key=openai_api_key,
                model="gpt-4o-mini",
                temperature=0.1,
                request_timeout=LLM_REQUEST_TIMEOUT
            )
        except Exception as e:
            logger.error(f"Failed to initialize ChatOpenAI: {e}")
            raise

        # Setup Jinja2 environment for templates
        template_dir = Path(__file__).parent / "templates"
        try:
            self.env = Environment(loader=FileSystemLoader(template_dir))
            logger.info(f"Loaded templates from {template_dir}")
        except Exception as e:
            logger.warning(f"Could not load template directory {template_dir}: {e}")
            self.env = None

        # Initialize XML parser
        self.xml_parser = XMLOutputParser()

    def _load_template(self, template_name: str, fallback_content: str) -> Template:
        """Load a template from file or use fallback content."""
        try:
            if self.env:
                return self.env.get_template(template_name)
            else:
                raise TemplateError("Template environment not initialized")
        except (TemplateError, Exception) as e:
            logger.warning(f"Could not load {template_name} template: {e}. Using fallback.")
            return Template(fallback_content)

    async def _invoke_llm_with_xml(self, system_message: str, prompt: str, phase_name: str) -> str:
        """Common method to invoke LLM and extract XML response."""
        messages = [("system", system_message), ("human", prompt)]

        try:
            logger.debug(f"Invoking LLM for {phase_name}")
            response = await self.llm.ainvoke(messages)

            if not response or not response.content:
                raise ValueError("Empty response from LLM")

            xml_content = self.extract_xml_from_response(response.content)
            if not xml_content:
                raise ValueError("Failed to extract XML from LLM response")

            logger.info(f"{phase_name} completed successfully")
            return xml_content
        except Exception as e:
            logger.error(f"{phase_name} failed: {e}")
            raise

    @async_timeout(PHASE1_ASYNC_TIMEOUT)
    async def phase1_identify_structure(self, text: str) -> str:
        """Phase 1: Identify the document structure and create XML headers/sections."""
        logger.info("Starting Phase 1: Structure identification")

        if not text:
            raise ValueError("Empty text provided for structure identification")

        fallback_template = """
You are a document structure analyst. Analyze the following document and identify its hierarchical structure.

<input_document>
{{ document_text }}
</input_document>

Identify individual documents/laws/articles that should be treated as separate searchable units.

Output a simple XML structure:
<document_structure>
    <document id="[number]" title="[title]">
        <start_marker>[Start text]</start_marker>
        <has_subsections>true/false</has_subsections>
    </document>
</document_structure>

Return ONLY the XML structure.
"""

        template = self._load_template('phase1_structure.jinja2', fallback_template)

        try:
            prompt = template.render(
                document_text=text  # Use full document
            )
        except Exception as e:
            logger.error(f"Failed to render phase1 template: {e}")
            raise

        return await self._invoke_llm_with_xml(
            "You are a document structure analyst that outputs valid XML.",
            prompt,
            "Phase 1 structure identification"
        )

    @async_timeout(PHASE2_ASYNC_TIMEOUT)
    async def phase2_extract_content(self, text: str, structure_xml: str) -> str:
        """Phase 2: Extract content based on the identified structure."""
        logger.info("Starting Phase 2: Content extraction")

        if not text or not structure_xml:
            raise ValueError("Text and structure_xml are required for content extraction")

        fallback_template = """
Extract content for each document based on the structure provided.

<document_structure>
{{ structure_xml }}
</document_structure>

<full_text>
{{ document_text }}
</full_text>

Create XML with complete content for each document:
<documents>
    <document id="[number]" title="[title]">
        <full_text><![CDATA[Complete document text]]></full_text>
        <metadata>
            <type>law</type>
        </metadata>
    </document>
</documents>

Use CDATA for all text. Return ONLY XML.
"""

        template = self._load_template('phase2_content.jinja2', fallback_template)

        try:
            prompt = template.render(
                structure_xml=structure_xml,
                document_text=text
            )
        except Exception as e:
            logger.error(f"Failed to render phase2 template: {e}")
            raise

        return await self._invoke_llm_with_xml(
            "You are a legal document content extractor that outputs valid XML with CDATA sections.",
            prompt,
            "Phase 2 content extraction"
        )

    def extract_xml_from_response(self, response: str) -> str:
        """
        Extract valid XML from LLM response

        Args:
            response: Raw LLM response text

        Returns:
            Extracted XML string
        """
        if not response:
            logger.warning("Empty response provided to extract_xml_from_response")
            return ""

        logger.debug("Extracting XML from LLM response")

        # Try to find XML content between tags
        xml_patterns = [
            r'<documents.*?>.*?</documents>',  # Match the full documents container
            r'<document_structure.*?>.*?</document_structure>',
            r'<laws>.*?</laws>',
            r'<\?xml.*?\?>.*'
        ]

        for pattern in xml_patterns:
            try:
                match = re.search(pattern, response, re.DOTALL | re.IGNORECASE)
                if match:
                    logger.debug(f"Found XML with pattern: {pattern}")
                    return match.group(0)
            except re.error as e:
                logger.warning(f"Regex error with pattern {pattern}: {e}")
                continue

        logger.debug("No XML pattern matched, attempting cleanup")
        cleaned = re.sub(r'```xml\s*', '', response)
        cleaned = re.sub(r'```\s*', '', cleaned)

        cleaned = cleaned.strip()
        if cleaned and (cleaned.startswith('<') or '<?xml' in cleaned):
            return cleaned

        logger.warning("Could not extract valid XML from response")
        return cleaned


    def validate_xml(self, xml_string: str) -> bool:
        """
        Validate that the XML is well-formed

        Args:
            xml_string: XML string to validate

        Returns:
            True if valid, False otherwise
        """
        if not xml_string:
            logger.warning("Empty XML string provided for validation")
            return False

        try:
            ET.fromstring(xml_string)
            return True
        except ET.ParseError as e:
            logger.warning(f"XML validation error: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error during XML validation: {e}")
            return False

    def save_xml_to_file(self, xml_content: str, filename: str) -> Optional[Path]:
        """Save XML content to a file."""
        if not xml_content:
            logger.warning("Empty XML content, not saving file")
            return None

        output_dir = Path("docs")
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            logger.error(f"Failed to create output directory: {e}")
            return None

        output_path = output_dir / filename

        if not xml_content.startswith('<?xml'):
            xml_content = '<?xml version="1.0" encoding="UTF-8"?>\n' + xml_content

        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(xml_content)
            logger.info(f"Saved XML to {output_path}")
            return output_path
        except (IOError, Exception) as e:
            logger.error(f"Failed to save XML file: {e}")
            return None

    def _validate_and_save_xml(self, xml_content: str, valid_filename: str,
                              fixed_filename: str, attempt_filename: str) -> str:
        """Validate XML and save with appropriate filename based on validation result."""
        if self.validate_xml(xml_content):
            logger.info("✓ XML is valid")
            self.save_xml_to_file(xml_content, valid_filename)
        else:
            logger.warning("XML validation failed, attempting to fix...")
            original_xml = xml_content
            xml_content = self.fix_common_xml_issues(xml_content)

            if self.validate_xml(xml_content):
                logger.info("Successfully fixed XML with BeautifulSoup")
                self.save_xml_to_file(xml_content, fixed_filename)
            else:
                logger.warning("Could not fully fix XML, using best effort")
                if xml_content != original_xml:
                    logger.info("Using BeautifulSoup cleaned version despite validation issues")
                self.save_xml_to_file(xml_content, attempt_filename)

        return xml_content

    def xml_to_documents(self, xml_content: str) -> List[Document]:
        """
        Convert XML content to LlamaIndex Document objects.
        Each <document> element becomes one Document object.
        """
        documents = []

        try:
            root = ET.fromstring(xml_content)

            # Find all document elements
            document_elements = root.findall('.//document')

            if not document_elements:
                logger.warning("No document elements found in XML")
                return documents

            # Parse each document
            for doc_elem in document_elements:
                doc_id = doc_elem.get('id')
                doc_title = doc_elem.get('title')

                # Get full text - preserve formatting including newlines
                full_text_elem = doc_elem.find('full_text')
                if full_text_elem is not None and full_text_elem.text:
                    # Only strip leading/trailing whitespace, preserve internal formatting
                    full_text = full_text_elem.text
                    # Remove excessive leading/trailing whitespace but keep internal structure
                    lines = full_text.split('\n')
                    # Find first and last non-empty lines
                    start_idx = 0
                    end_idx = len(lines) - 1
                    while start_idx < len(lines) and not lines[start_idx].strip():
                        start_idx += 1
                    while end_idx >= 0 and not lines[end_idx].strip():
                        end_idx -= 1
                    if start_idx <= end_idx:
                        full_text = '\n'.join(lines[start_idx:end_idx + 1])
                    else:
                        full_text = ""
                else:
                    full_text = ""

                if not full_text:
                    logger.warning(f"Document {doc_id} has no content, skipping")
                    continue

                # Extract metadata
                metadata = {
                    "Section": f"Law {doc_id}: {doc_title}" if doc_id and doc_title else f"Document {doc_id}",
                    "Number": int(doc_id) if doc_id and doc_id.isdigit() else doc_id,
                    "Title": doc_title,
                    "Type": "Law"
                }

                # Extract additional metadata if present
                metadata_elem = doc_elem.find('metadata')
                if metadata_elem is not None:
                    # Extract type
                    type_elem = metadata_elem.find('type')
                    if type_elem is not None and type_elem.text:
                        metadata["Type"] = type_elem.text.strip().title()

                    # Extract subsections included
                    subsections_elem = metadata_elem.find('subsections_included')
                    if subsections_elem is not None and subsections_elem.text:
                        metadata["Subsections"] = subsections_elem.text.strip()

                    # Extract key provisions
                    provisions_elem = metadata_elem.find('key_provisions')
                    if provisions_elem is not None and provisions_elem.text:
                        metadata["Provisions"] = provisions_elem.text.strip()

                    # Extract penalties
                    penalties_elem = metadata_elem.find('penalties')
                    if penalties_elem is not None and penalties_elem.text:
                        metadata["Penalties"] = penalties_elem.text.strip()

                # Create Document object
                doc = Document(
                    text=full_text,
                    metadata=metadata
                )
                documents.append(doc)

        except ET.ParseError as e:
            logger.error(f"Error parsing XML for document conversion: {e}")
            return documents
        except Exception as e:
            logger.error(f"Unexpected error converting XML to documents: {e}")
            return documents

        logger.info(f"Successfully created {len(documents)} documents from XML")
        return documents


    async def parse_document(self, pdf_path: str = "docs/laws.pdf") -> List[Document]:
        """
        Main method to parse a document using the two-phase approach

        Args:
            pdf_path: Path to PDF document

        Returns:
            List of Document objects

        Raises:
            Exception: If parsing fails
        """
        logger.info(f"Starting two-phase XML parsing for {pdf_path}")

        # Validate input path
        pdf_file = Path(pdf_path)
        if not pdf_file.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        # Load PDF
        logger.info("Loading PDF...")
        try:
            loader = PyPDFLoader(str(pdf_file))
            pages = loader.load()

            if not pages:
                raise ValueError("PDF has no pages")

            full_text = "\n".join([page.page_content for page in pages])
            logger.info(f"Loaded {len(pages)} pages from PDF")

        except Exception as e:
            logger.error(f"Failed to load PDF: {e}")
            raise

        # Phase 1: Identify structure
        logger.info("Phase 1: Identifying document structure...")
        try:
            structure_xml = await self.phase1_identify_structure(full_text)

        except Exception as e:
            logger.error(f"Phase 1 failed: {e}")
            raise

        # Validate and save structure XML
        structure_xml = self._validate_and_save_xml(
            structure_xml,
            "document_structure.xml",
            "document_structure_fixed.xml",
            "document_structure_attempt.xml"
        )

        # Phase 2: Extract content based on structure
        logger.info("Phase 2: Extracting content based on structure...")
        try:
            content_xml = await self.phase2_extract_content(full_text, structure_xml)

        except Exception as e:
            logger.error(f"Phase 2 failed: {e}")
            raise

        # Validate and save content XML
        content_xml = self._validate_and_save_xml(
            content_xml,
            "parsed_laws.xml",
            "parsed_laws_fixed.xml",
            "parsed_laws_attempt.xml"
        )

        # Convert XML to Document objects
        logger.info("Converting XML to Document objects...")
        try:
            documents = self.xml_to_documents(content_xml)
            logger.info(f"✓ Created {len(documents)} documents")
        except Exception as e:
            logger.error(f"Failed to convert XML to documents: {e}")
            # Return empty list rather than crashing
            documents = []

        return documents


    def fix_common_xml_issues(self, xml_string: str) -> str:
        """
        Fix common XML issues using BeautifulSoup with lxml parser

        Args:
            xml_string: Potentially malformed XML string

        Returns:
            Fixed XML string
        """
        if not xml_string:
            return xml_string

        logger.debug("Attempting to fix XML issues with BeautifulSoup")

        try:
            # First, do minimal pre-processing to help BeautifulSoup
            # Fix CDATA sections that might be malformed
            xml_string = re.sub(
                r'<!\[CDATA\[(.*?)\]\]>',
                lambda m: f'<![CDATA[{m.group(1).replace("]]>", "]]&gt;")}]]>',
                xml_string,
                flags=re.DOTALL
            )

            # Remove control characters that are invalid in XML
            xml_string = ''.join(char for char in xml_string if ord(char) >= 32 or char in '\n\r\t')

            # Use BeautifulSoup with lxml-xml parser to fix the XML
            # The 'xml' parser is more strict but still fixes many issues
            # If that fails, fall back to the more lenient 'lxml' HTML parser
            try:
                # Try XML parser first (preserves more XML-specific features)
                soup = BeautifulSoup(xml_string, 'xml')
                # Check if soup parsed anything meaningful
                if not soup.get_text(strip=True):
                    raise ValueError("XML parser produced empty content")
                fixed_xml = str(soup)
                logger.debug("Successfully fixed XML with xml parser")
            except Exception as xml_parse_error:
                logger.debug(f"XML parser failed: {xml_parse_error}, trying lxml-html parser")
                # Fall back to more lenient lxml HTML parser
                soup = BeautifulSoup(xml_string, 'lxml')
                # Extract just the body content since lxml-html adds html/body tags
                if soup.body:
                    # Get all children of body
                    body_contents = []
                    for child in soup.body.children:
                        if str(child).strip():
                            body_contents.append(str(child))
                    fixed_xml = ''.join(body_contents)
                else:
                    fixed_xml = str(soup)
                logger.debug("Fixed XML with lxml-html parser")

            # Ensure XML declaration is present if it was in the original
            if xml_string.strip().startswith('<?xml') and not fixed_xml.strip().startswith('<?xml'):
                # Extract the original XML declaration
                xml_decl_match = re.match(r'(<\?xml[^?]*\?>)', xml_string.strip())
                if xml_decl_match:
                    fixed_xml = xml_decl_match.group(1) + '\n' + fixed_xml

            # Validate that we haven't lost important content
            # Quick check: ensure we have at least some tags
            if '<' not in fixed_xml or '>' not in fixed_xml:
                logger.warning("BeautifulSoup returned no valid XML, returning original")
                return xml_string

            return fixed_xml

        except ImportError as e:
            logger.error(f"BeautifulSoup or lxml not installed: {e}")
            logger.info("Falling back to basic XML fixing")
            # Fall back to basic fixing if BeautifulSoup not available
            return self._basic_xml_fix(xml_string)
        except Exception as e:
            logger.error(f"Error fixing XML with BeautifulSoup: {e}")
            # Return original if fixing fails completely
            return xml_string

    def _basic_xml_fix(self, xml_string: str) -> str:
        """
        Basic XML fixing without BeautifulSoup (fallback method)

        Args:
            xml_string: Potentially malformed XML string

        Returns:
            Minimally fixed XML string
        """
        try:
            # Fix common entity issues
            # Replace unescaped ampersands (but not in entities)
            xml_string = re.sub(r'&(?![a-zA-Z]+;|#[0-9]+;|#x[0-9a-fA-F]+;)', '&amp;', xml_string)

            # Remove control characters
            xml_string = ''.join(char for char in xml_string if ord(char) >= 32 or char in '\n\r\t')

            return xml_string
        except Exception as e:
            logger.error(f"Error in basic XML fix: {e}")
            return xml_string


class EnhancedDocumentService:
    """
    Enhanced document service using two-phase XML parsing
    """

    def __init__(self, use_two_phase: bool = True):
        self.use_two_phase = use_two_phase
        self.api_key = os.environ.get('OPENAI_API_KEY', 'test_key')
        self.logger = logging.getLogger(__name__)

    def create_documents(self) -> List[Document]:
        """
        Create documents using two-phase XML parsing or fallback

        Returns:
            List of Document objects
        """
        if self.use_two_phase and self.api_key != 'test_key':
            try:
                parser = TwoPhaseXMLParser(self.api_key)

                # Run async parsing with proper event loop handling
                try:
                    # Try to get current event loop
                    asyncio.get_running_loop()
                    # We're in an async context, can't use run_until_complete
                    self.logger.warning("Already in async context, using sync fallback")
                    raise RuntimeError("Cannot run async parser in existing event loop")
                except RuntimeError:
                    # No running loop, we can create one
                    documents = asyncio.run(parser.parse_document())

                if documents:
                    self.logger.info(f"Successfully parsed {len(documents)} documents")
                    return documents
                else:
                    self.logger.warning("No documents returned from parser")
                    raise ValueError("Parser returned empty document list")

            except Exception as e:
                self.logger.error(f"Two-phase parsing failed: {e}")
                self.logger.info("Falling back to basic parsing...")


if __name__ == "__main__":
    # Test the two-phase parser
    import asyncio
    from dotenv import load_dotenv

    load_dotenv()

    # Configure logging for testing
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    async def test():
        api_key = os.environ.get('OPENAI_API_KEY')
        if not api_key or api_key == 'test_key':
            logger.error("Please set OPENAI_API_KEY environment variable to test")
            return

        try:
            parser = TwoPhaseXMLParser(api_key)
            documents = await parser.parse_document()

            logger.info(f"\nParsed {len(documents)} documents")
            for i, doc in enumerate(documents[:3], 1):  # Show first 3
                logger.info(f"Document {i}:")
                logger.info(f"  Section: {doc.metadata.get('Section')}")
                logger.info(f"  Type: {doc.metadata.get('Type')}")
                logger.info(f"  Text preview: {doc.text[:100]}...")

        except Exception as e:
            logger.error(f"Test failed: {e}", exc_info=True)

    asyncio.run(test())