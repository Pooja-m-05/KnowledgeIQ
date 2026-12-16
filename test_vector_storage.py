import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct

# Load environment variables
load_dotenv()

# Load embedding model
model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

# Connect to Qdrant
client = QdrantClient(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY")
)

# Collection name
collection_name = "knowledgeiq_documents"

# Sample document
text = "KnowledgeIQ is an intelligent knowledge management system."

# Generate embedding
vector = model.encode(text).tolist()

# Create a point
point = PointStruct(
    id=1,
    vector=vector,
    payload={
        "document_name": "sample_document",
        "text": text
    }
)

# Store vector in Qdrant
client.upsert(
    collection_name=collection_name,
    points=[point]
)

print("Vector stored successfully!")

# Retrieve stored point
result = client.retrieve(
    collection_name=collection_name,
    ids=[1],
    with_payload=True,
    with_vectors=False
)

print("Retrieved document:")
print(result[0].payload)