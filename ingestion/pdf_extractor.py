
from pathlib import Path
from pypdf import PdfReader


def extract_pdf_text(pdf_path):
    """
    Extract text from a PDF file page by page.
    """

    pdf_path = Path(pdf_path)

    # Check whether the PDF exists
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    # Check the file extension
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    try:
        # Open the PDF
        reader = PdfReader(str(pdf_path))

        extracted_pages = []

        # Extract text from each page
        for page_number, page in enumerate(reader.pages, start=1):

            page_text = page.extract_text() or ""

            extracted_pages.append({
                "page_number": page_number,
                "text": page_text.strip()
            })

        print("PDF text extraction completed!")
        print("Total pages:", len(extracted_pages))

        return extracted_pages

    except Exception as error:
        raise ValueError(f"PDF extraction failed: {error}") from error


print("KnowledgeIQ PDF extractor loaded successfully!")
