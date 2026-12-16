
from sentence_transformers import SentenceTransformer

from config import EMBEDDING_MODEL


# Load the embedding model
print("Loading KnowledgeIQ embedding model...")

embedding_model = SentenceTransformer(EMBEDDING_MODEL)

print("KnowledgeIQ embedding model loaded successfully!")


def generate_embedding(text):
    """
    Convert a single text into a 384-dimensional vector.
    """

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Input text must be a non-empty string.")

    embedding = embedding_model.encode(
        text,
        normalize_embeddings=True
    )

    return embedding.tolist()


def generate_embeddings(chunks):
    """
    Convert multiple text chunks into embedding vectors.
    """

    if not chunks:
        raise ValueError("No text chunks provided.")

    if not all(isinstance(chunk, str) and chunk.strip() for chunk in chunks):
        raise ValueError("Every chunk must be a non-empty string.")

    embeddings = embedding_model.encode(
        chunks,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    return embeddings.tolist()


print("KnowledgeIQ embedding service loaded successfully!")
