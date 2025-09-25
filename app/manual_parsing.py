import os
from dataclasses import dataclass
from dotenv import load_dotenv
from llama_index.core import Document
from pydantic import BaseModel

load_dotenv()

key = os.environ.get('OPENAI_API_KEY', 'test_key')

@dataclass
class Input:
    query: str
    file_path: str

@dataclass
class Citation:
    source: str
    text: str

class Output(BaseModel):
    query: str
    response: str
    citations: list[Citation]

class DocumentService:

    """
    Service to load the pdf and extract its contents.
    Creates Document objects that can be loaded into the QdrantService.
    """

    def create_documents(self) -> list[Document]:
        """
        Parse the Game of Thrones laws PDF and create Document objects.
        Each main law (1-11) becomes a separate Document with all its subsections.
        """
        import re

        import PyPDF2

        pdf_path = "docs/laws.pdf"
        docs = []

        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)

                full_text = ""
                for page in pdf_reader.pages:
                    full_text += page.extract_text()

            full_text = re.sub(r'\n+', '\n', full_text)
            full_text = re.sub(r' +', ' ', full_text)

            laws_data = [
                {
                    "number": 1,
                    "title": "Peace",
                    "pattern": r"1\.\s*Peace(.*?)(?=2\.\s*Religion|$)"
                },
                {
                    "number": 2,
                    "title": "Religion",
                    "pattern": r"2\.\s*Religion(.*?)(?=3\.\s*Widows|$)"
                },
                {
                    "number": 3,
                    "title": "Widows",
                    "pattern": r"3\.\s*Widows(.*?)(?=4\.\s*Trials|$)"
                },
                {
                    "number": 4,
                    "title": "Trials",
                    "pattern": r"4\.\s*Trials(.*?)(?=5\.\s*Taxes|$)"
                },
                {
                    "number": 5,
                    "title": "Taxes",
                    "pattern": r"5\.\s*Taxes(.*?)(?=6\.\s*Thievery|$)"
                },
                {
                    "number": 6,
                    "title": "Thievery",
                    "pattern": r"6\.\s*Thievery(.*?)(?=7\.\s*Poaching|$)"
                },
                {
                    "number": 7,
                    "title": "Poaching",
                    "pattern": r"7\.\s*Poaching(.*?)(?=8\.\s*Outlawry|$)"
                },
                {
                    "number": 8,
                    "title": "Outlawry",
                    "pattern": r"8\.\s*Outlawry(.*?)(?=9\.\s*Slavery|$)"
                },
                {
                    "number": 9,
                    "title": "Slavery",
                    "pattern": r"9\.\s*Slavery(.*?)(?=10\.\s*Watch|$)"
                },
                {
                    "number": 10,
                    "title": "Watch",
                    "pattern": r"10\.\s*Watch(.*?)(?=11\.\s*Baking|$)"
                },
                {
                    "number": 11,
                    "title": "Baking",
                    "pattern": r"11\.\s*Baking(.*?)(?=Citations:|$)"
                }
            ]

            for law in laws_data:
                match = re.search(law["pattern"], full_text, re.DOTALL | re.IGNORECASE)
                if match:
                    law_content = match.group(1).strip()

                    law_content = re.sub(r'\s+', ' ', law_content)
                    law_content = re.sub(r'(?<=[.!?])\s+(?=\d+\.)', '\n', law_content)

                    full_law_text = f"{law['title']}\n{law_content}"

                    doc = Document(
                        text=full_law_text,
                        metadata={
                            "Section": f"Law {law['number']} - {law['title']}",
                            "Number": law['number']
                        }
                    )
                    docs.append(doc)

            if len(docs) < 11:
                raise ValueError(f"Failed to parse all laws from PDF. Expected 11 laws, but only found {len(docs)}. Please check PDF format.")

        except FileNotFoundError:
            raise FileNotFoundError(f"PDF file not found at path: {pdf_path}")
        except ValueError:
            raise
        except Exception as e:
            raise RuntimeError(f"Error processing PDF: {e}")

        return docs
