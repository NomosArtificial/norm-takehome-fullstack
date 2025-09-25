#!/usr/bin/env python
"""
Test script for document parsing functionality.
Tests the DocumentService to ensure it properly extracts all 11 laws from the PDF.
"""

import os
import sys
import glob
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

from app.utils import DocumentService


def clear_xml_files():
    """Clear previous XML files to see fresh results."""
    xml_files = glob.glob('docs/*.xml')
    for f in xml_files:
        os.remove(f)
        print(f'Removed {f}')
    if xml_files:
        print()


def test_document_parsing():
    """Test the document parsing functionality."""

    # Check API key
    api_key = os.environ.get('OPENAI_API_KEY', 'test_key')
    if api_key == 'test_key':
        print("❌ Error: OPENAI_API_KEY not set")
        return False

    print("=" * 60)
    print("DOCUMENT PARSING TEST")
    print("=" * 60)
    print(f"API Key: {'✅ Set' if api_key != 'test_key' else '❌ Not set'}")
    print()

    # Clear old XML files
    clear_xml_files()

    # Create document service and extract documents
    print("📄 Parsing PDF document...")
    print("-" * 40)

    doc_service = DocumentService()

    try:
        docs = doc_service.create_documents()

        print(f"\n✅ Successfully created {len(docs)} document(s)")
        print("=" * 60)

        # Check if all 11 laws were extracted
        expected_count = 11
        if len(docs) == expected_count:
            print(f"🎉 SUCCESS: All {expected_count} laws were extracted!")
        else:
            print(f"⚠️  WARNING: Expected {expected_count} laws but got {len(docs)}")

        print("\n📋 Document Summary:")
        print("-" * 40)

        # Show all documents
        total_chars = 0
        for i, doc in enumerate(docs, 1):
            doc_num = doc.metadata.get("Number", "?")
            doc_title = doc.metadata.get("Title", "Unknown")
            doc_type = doc.metadata.get("Type", "Unknown")
            text_len = len(doc.text)
            total_chars += text_len

            print(f"{i:2}. Law {doc_num}: {doc_title:15} | Type: {doc_type:10} | {text_len:5} chars")

            # Show subsections if present
            if doc.metadata.get("Subsections"):
                print(f"    └─ Subsections: {doc.metadata['Subsections']}")

        print("-" * 40)
        print(f"Total characters extracted: {total_chars:,}")

        # Show sample content from first and last documents
        if docs:
            print("\n📝 Sample Content:")
            print("-" * 40)

            print(f"\nFirst Law (Law {docs[0].metadata.get('Number')}):")
            print(f"Text preview: {docs[0].text[:200]}...")

            if len(docs) > 1:
                print(f"\nLast Law (Law {docs[-1].metadata.get('Number')}):")
                print(f"Text preview: {docs[-1].text[:200]}...")

        # Check generated XML files
        print("\n📁 Generated XML Files:")
        print("-" * 40)
        xml_files = glob.glob('docs/*.xml')
        for xml_file in xml_files:
            size = os.path.getsize(xml_file)
            print(f"  - {xml_file}: {size:,} bytes")

        print("\n" + "=" * 60)

        # Return success based on document count
        return len(docs) == expected_count

    except Exception as e:
        print(f"\n❌ Error creating documents: {e}")
        import traceback
        print("\nTraceback:")
        traceback.print_exc()
        return False


if __name__ == "__main__":
    # Run the test
    success = test_document_parsing()

    # Exit with appropriate code
    if success:
        print("\n✅ Test PASSED")
        sys.exit(0)
    else:
        print("\n❌ Test FAILED")
        sys.exit(1)