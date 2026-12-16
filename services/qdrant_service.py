
from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    PayloadSchemaType
)

from config import (
    QDRANT_URL,
    QDRANT_API_KEY,
    COLLECTION_NAME,
    VECTOR_SIZE
)


# Connect to Qdrant Cloud
client = QdrantClient(
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY,
    check_compatibility=False
)


def create_collection():
    """Create the KnowledgeIQ vector collection if needed."""

    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=VECTOR_SIZE,
                distance=Distance.COSINE
            )
        )
        print("Qdrant collection created successfully!")
    else:
        print("Qdrant collection already exists!")


def create_document_id_index():
    """Create an index for filtering vectors by document ID."""

    client.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name="document_id",
        field_schema=PayloadSchemaType.INTEGER,
        wait=True
    )

    print("Document ID payload index created successfully!")


def delete_document_vectors(document_id):
    """Delete all existing vectors belonging to a document."""

    if document_id is None:
        raise ValueError("Document ID cannot be None.")

    # Ensure the document ID index exists
    create_document_id_index()

    # Delete existing vectors for this document
    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=Filter(
            must=[
                FieldCondition(
                    key="document_id",
                    match=MatchValue(value=document_id)
                )
            ]
        ),
        wait=True
    )

    print("Existing document vectors deleted successfully!")


def store_embeddings(
    chunks,
    embeddings,
    document_id,
    chunk_indices=None,
    page_numbers=None
):
    """Replace existing document vectors and store updated embeddings."""

    # Validate document ID
    if document_id is None:
        raise ValueError("Document ID cannot be None.")

    # Validate chunks and embeddings
    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings count must match.")

    if not chunks:
        raise ValueError("No chunks provided.")

    # Prepare metadata
    if chunk_indices is None:
        chunk_indices = list(range(len(chunks)))

    if page_numbers is None:
        page_numbers = [None] * len(chunks)

    if len(chunk_indices) != len(chunks):
        raise ValueError("Chunk indices count must match chunks.")

    if len(page_numbers) != len(chunks):
        raise ValueError("Page numbers count must match chunks.")

    # Validate embedding dimensions before deleting old vectors
    for embedding in embeddings:
        if len(embedding) != VECTOR_SIZE:
            raise ValueError("Embedding dimension must be 384.")

    # Create index and remove old vectors
    delete_document_vectors(document_id)

    # Prepare new Qdrant points
    points = []

    for chunk, embedding, index, page in zip(
        chunks,
        embeddings,
        chunk_indices,
        page_numbers
    ):

        point = PointStruct(
            id=str(uuid4()),
            vector=embedding,
            payload={
                "document_id": document_id,
                "text": chunk,
                "chunk_index": index,
                "page_number": page
            }
        )

        points.append(point)

    # Store new vectors in Qdrant
    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True
    )

    print("Embeddings stored successfully!")
    print("Total vectors stored:", len(points))

    return len(points)


print("KnowledgeIQ Qdrant service loaded successfully!")
