
from pathlib import Path

from ingestion.file_extractor import extract_document_text
from ingestion.text_cleaner import clean_text
from ingestion.text_chunker import split_text


def process_document(file_path):
    """
    Extract, clean and split a document into chunks.
    Preserve PDF page numbers for source citations.
    """

    file_path = Path(file_path)

    print("\nStarting document processing...")
    print("--------------------------------")

    # Step 1: Extract document content
    extracted_pages = extract_document_text(file_path)

    print("\nStep 1: Text extraction completed.")

    # Step 2: Clean each extracted page separately
    cleaned_pages = []

    for page in extracted_pages:

        cleaned_text = clean_text(page["text"])

        if cleaned_text.strip():
            cleaned_pages.append({
                "page_number": page["page_number"],
                "text": cleaned_text
            })

    print("Step 2: Text cleaning completed.")

    # Step 3: Split each page into chunks
    chunks = []
    page_numbers = []

    for page in cleaned_pages:

        page_chunks = split_text(
            page["text"],
            chunk_size=500,
            chunk_overlap=50
        )

        for chunk in page_chunks:
            chunks.append(chunk)
            page_numbers.append(page["page_number"])

    # Step 4: Generate chunk indices
    chunk_indices = list(range(len(chunks)))

    print("Step 3: Text chunking completed.")

    # Step 5: Combine cleaned text
    combined_text = "\n\n".join(
        page["text"] for page in cleaned_pages
    )

    print("--------------------------------")
    print("Document processing successful!")
    print("Total characters:", len(combined_text))
    print("Total chunks:", len(chunks))

    return {
        "file_name": file_path.name,
        "extracted_text": extracted_pages,
        "cleaned_text": combined_text,
        "chunks": chunks,
        "chunk_indices": chunk_indices,
        "page_numbers": page_numbers
    }


print("KnowledgeIQ document processor loaded successfully!")
