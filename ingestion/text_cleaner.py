
import re
import unicodedata


def clean_text(text):
    """
    Clean extracted document text before chunking and embedding.
    """

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    if not text.strip():
        raise ValueError("Input text is empty.")

    # Normalize Unicode characters
    text = unicodedata.normalize("NFKC", text)

    # Remove null characters
    text = text.replace("\x00", "")

    # Remove unnecessary control characters
    text = "".join(
        char for char in text
        if char.isprintable() or char in "\n\t"
    )

    # Replace multiple spaces and tabs with a single space
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n\s*\n+", "\n\n", text)

    # Remove leading and trailing whitespace
    text = text.strip()

    return text


print("KnowledgeIQ text cleaner loaded successfully!")
