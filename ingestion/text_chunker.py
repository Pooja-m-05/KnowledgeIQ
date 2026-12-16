
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_text(text, chunk_size=500, chunk_overlap=50):
    """
    Divide cleaned document text into smaller chunks.
    """

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    if not text.strip():
        raise ValueError("Input text is empty.")

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "Chunk overlap must be non-negative and smaller than chunk size."
        )

    # Create the text splitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", " ", ""]
    )

    # Divide text into chunks
    chunks = text_splitter.split_text(text)

    print("Text chunking completed successfully!")
    print("Total chunks:", len(chunks))

    return chunks


print("KnowledgeIQ text chunker loaded successfully!")
