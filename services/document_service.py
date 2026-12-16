
from pathlib import Path
from uuid import uuid4

from database.crud import create_document
from ingestion.document_processor import process_document
from services.embedding_service import generate_embeddings
from services.qdrant_service import store_embeddings


# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Upload directory
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Supported document formats
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}

# Maximum file size: 20 MB
MAX_FILE_SIZE = 20 * 1024 * 1024


def validate_document(uploaded_file):

    filename = Path(uploaded_file.name).name
    file_extension = Path(filename).suffix.lower()

    if file_extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            "Unsupported file format. Upload PDF, DOCX or TXT."
        )

    file_data = uploaded_file.getvalue()

    if not file_data:
        raise ValueError("The uploaded file is empty.")

    if len(file_data) > MAX_FILE_SIZE:
        raise ValueError("File size exceeds the 20 MB limit.")

    return filename, file_extension, file_data


def save_document(uploaded_file, user_id):

    file_path = None

    try:
        # Step 1: Validate uploaded document
        filename, extension, file_data = validate_document(uploaded_file)

        # Step 2: Generate a unique filename
        unique_filename = f"{uuid4().hex}{extension}"
        file_path = UPLOAD_DIR / unique_filename

        # Step 3: Save document locally
        file_path.write_bytes(file_data)

        # Step 4: Save document information in MySQL
        document = create_document(
            user_id=user_id,
            document_name=filename,
            file_type=extension.lstrip("."),
            file_path=str(file_path),
            file_size=len(file_data)
        )

        if document is None:
            file_path.unlink(missing_ok=True)
            return None

        print("Document uploaded successfully!")
        print("Document ID:", document.id)
        print("Document Name:", document.document_name)

        return document

    except Exception as error:

        if file_path is not None:
            file_path.unlink(missing_ok=True)

        print("Document upload failed:", error)
        return None


def process_and_store_document(document):

    try:
        print("\nStarting document ingestion...")
        print("--------------------------------")

        # Step 1: Extract, clean and split document text
        processed_data = process_document(document.file_path)

        chunks = processed_data["chunks"]

        # Step 2: Generate embeddings
        embeddings = generate_embeddings(chunks)

        # Step 3: Retrieve chunk metadata
        chunk_indices = processed_data["chunk_indices"]
        page_numbers = processed_data["page_numbers"]

        # Step 4: Store embeddings and metadata in Qdrant
        stored_count = store_embeddings(
            chunks=chunks,
            embeddings=embeddings,
            document_id=document.id,
            chunk_indices=chunk_indices,
            page_numbers=page_numbers
        )

        print("--------------------------------")
        print("Document ingestion completed successfully!")
        print("Document ID:", document.id)
        print("Total chunks stored:", stored_count)

        return True

    except Exception as error:

        print("Document ingestion failed:", error)
        return False


print("KnowledgeIQ document service loaded successfully!")
