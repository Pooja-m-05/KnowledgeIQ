

from pathlib import Path

from ingestion.pdf_extractor import extract_pdf_text
from ingestion.docx_extractor import extract_docx_text
from ingestion.text_extractor import extract_txt_text


def extract_document_text(file_path):
    """
    Extract text based on document format.
    Preserve page numbers for PDF documents.
    """

    file_path = Path(file_path)

    # Check whether the file exists
    if not file_path.exists():
        raise FileNotFoundError(
            f"Document not found: {file_path}"
        )

    # Identify file extension
    extension = file_path.suffix.lower()

    # Extract PDF content page by page
    if extension == ".pdf":

        pages = extract_pdf_text(file_path)

        extracted_pages = []

        for page_number, page in enumerate(pages, start=1):

            page_text = page.get("text", "").strip()

            if page_text:
                extracted_pages.append({
                    "page_number": page_number,
                    "text": page_text
                })

    # Extract DOCX content
    elif extension == ".docx":

        extracted_text = extract_docx_text(file_path)

        extracted_pages = [{
            "page_number": None,
            "text": extracted_text
        }]

    # Extract TXT content
    elif extension == ".txt":

        extracted_text = extract_txt_text(file_path)

        extracted_pages = [{
            "page_number": None,
            "text": extracted_text
        }]

    else:
        raise ValueError(
            f"Unsupported document format: {extension}"
        )

    # Remove empty content
    extracted_pages = [
        page for page in extracted_pages
        if page["text"].strip()
    ]

    if not extracted_pages:
        raise ValueError(
            "No readable text found in the document."
        )

    total_characters = sum(
        len(page["text"]) for page in extracted_pages
    )

    print("Document extraction completed successfully!")
    print("File:", file_path.name)
    print("Total pages:", len(extracted_pages))
    print("Extracted characters:", total_characters)

    return extracted_pages


print("KnowledgeIQ common document extractor loaded successfully!")
