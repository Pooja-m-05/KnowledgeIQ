
from pathlib import Path


def extract_txt_text(txt_path):
    """
    Extract text from a TXT file.
    """

    txt_path = Path(txt_path)

    # Check whether the file exists
    if not txt_path.exists():
        raise FileNotFoundError(f"TXT file not found: {txt_path}")

    # Check file extension
    if txt_path.suffix.lower() != ".txt":
        raise ValueError("Only TXT files are supported.")

    try:
        # Read the text file
        extracted_text = txt_path.read_text(
            encoding="utf-8",
            errors="replace"
        )

        print("TXT text extraction completed!")
        print("Total characters:", len(extracted_text))

        return extracted_text

    except OSError as error:
        raise ValueError(f"TXT extraction failed: {error}") from error


print("KnowledgeIQ TXT extractor loaded successfully!")
