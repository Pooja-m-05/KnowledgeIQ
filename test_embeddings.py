from sentence_transformers import SentenceTransformer

# Load embedding model
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

print("Loading embedding model...")

model = SentenceTransformer(MODEL_NAME)

# Sample document text
text = "KnowledgeIQ is an intelligent knowledge management system."

# Convert text into vector
embedding = model.encode(text)

# Display results
print("--------------------------------")
print("Embedding model loaded successfully!")
print("Original text:", text)
print("Vector dimensions:", len(embedding))
print("First 5 vector values:", embedding[:5])
print("--------------------------------")