import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

# Load environment variables
load_dotenv()

# Connect to Qdrant Cloud
client = QdrantClient(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY")
)

# Collection configuration
COLLECTION_NAME = "knowledgeiq_documents"
VECTOR_SIZE = 384

# Check whether collection already exists
existing_collections = [
    collection.name
    for collection in client.get_collections().collections
]

if COLLECTION_NAME not in existing_collections:

    # Create collection
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=VECTOR_SIZE,
            distance=Distance.COSINE
        )
    )

    print("KnowledgeIQ collection created successfully!")

else:
    print("KnowledgeIQ collection already exists!")

# Display collection details
collection_info = client.get_collection(COLLECTION_NAME)

print("--------------------------------")
print("Collection:", COLLECTION_NAME)
print("Vector configuration:", collection_info.config.params.vectors)
print("--------------------------------")