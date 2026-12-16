
from pathlib import Path
from docx import Document


def extract_docx_text(docx_path):
    """
    Extract text from a Word DOCX document.
    """

    docx_path = Path(docx_path)

    # Check whether the file exists
    if not docx_path.exists():
        raise FileNotFoundError(f"DOCX file not found: {docx_path}")

    # Check file extension
    if docx_path.suffix.lower() != ".docx":
        raise ValueError("Only DOCX files are supported.")

    try:
        # Open the Word document
        document = Document(str(docx_path))

        extracted_paragraphs = []

        # Extract text from paragraphs
        for paragraph in document.paragraphs:

            paragraph_text = paragraph.text.strip()

            if paragraph_text:
                extracted_paragraphs.append(paragraph_text)

        # Extract text from tables
        for table in document.tables:

            for row in table.rows:

                row_text = [
                    cell.text.strip() for cell in row.cells
                ]

                extracted_paragraphs.append(
                    " | ".join(row_text)
                )

        extracted_text = "\n".join(extracted_paragraphs)

        print("DOCX text extraction completed!")
        print("Total paragraphs and rows:", len(extracted_paragraphs))

        return extracted_text

    except Exception as error:
        raise ValueError(f"DOCX extraction failed: {error}") from error


print("KnowledgeIQ DOCX extractor loaded successfully!")
