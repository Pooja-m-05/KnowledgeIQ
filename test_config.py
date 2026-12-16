import os
from dotenv import load_dotenv

# Load credentials from .env
load_dotenv()

# Check whether credentials exist
gemini_key = os.getenv("GEMINI_API_KEY")
qdrant_url = os.getenv("QDRANT_URL")
qdrant_key = os.getenv("QDRANT_API_KEY")

print("KnowledgeIQ Credential Verification")
print("-----------------------------------")

print("Gemini API Key:", "Available" if gemini_key else "Missing")
print("Qdrant URL:", "Available" if qdrant_url else "Missing")
print("Qdrant API Key:", "Available" if qdrant_key else "Missing")

print("-----------------------------------")