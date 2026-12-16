
from services.gemini_service import generate_response

from database.crud import (
    get_document_by_id,
    save_generated_notes
)

from services.search_service import get_all_document_chunks


def generate_document_notes(document_id, user_id):
    """
    Generate structured notes from an uploaded document
    and automatically save them in MySQL.
    """

    # Step 1: Validate document ID
    if not isinstance(document_id, int) or document_id <= 0:
        raise ValueError("Invalid document ID.")

    # Step 2: Retrieve document details
    document = get_document_by_id(document_id)

    if document is None:
        raise ValueError("Document not found.")

    # Step 3: Verify document ownership
    if document.user_id != user_id:
        raise PermissionError(
            "You do not have access to this document."
        )

    # Step 4: Retrieve all document chunks
    chunks = get_all_document_chunks(document_id)

    if not chunks:
        return None

    # Step 5: Combine all document content
    context = "\n\n".join(
        chunk["text"]
        for chunk in chunks
        if chunk.get("text")
    )

    if not context.strip():
        return None

    # Step 6: Create Gemini prompt
    prompt = f"""
You are an expert academic note-making assistant.

Generate comprehensive study notes using only
the information provided below.

Follow this structure:

# Document Title

## 1. Introduction

## 2. Main Topics

## 3. Important Concepts

## 4. Key Points

## 5. Important Definitions

## 6. Important Information

## 7. Conclusion

Instructions:
- Use simple English.
- Use headings and bullet points.
- Highlight important terms.
- Include important dates and numbers.
- Avoid unnecessary repetition.
- Do not invent information.

DOCUMENT CONTENT:

{context}

Generate the complete study notes.
"""

    # Step 7: Generate notes using Gemini
    notes = generate_response(prompt)

    if not notes or not notes.strip():
        print("Notes generation failed!")
        return None

    # Step 8: Extract a title from generated notes
    note_title = document.document_name

    for line in notes.splitlines():
        cleaned_line = line.strip().lstrip("#").strip()

        if cleaned_line:
            note_title = cleaned_line[:255]
            break

    # Step 9: Save notes in MySQL
    saved_note = save_generated_notes(
        user_id=user_id,
        document_id=document_id,
        note_title=note_title,
        note_content=notes
    )

    if saved_note is None:
        print("Notes generated but database saving failed!")
        return {
            "note_id": None,
            "title": note_title,
            "notes": notes,
            "saved": False
        }

    print("Auto Notes generated successfully!")
    print("Document ID:", document_id)
    print("Chunks processed:", len(chunks))
    print("Note ID:", saved_note.id)

    return {
        "note_id": saved_note.id,
        "title": note_title,
        "notes": notes,
        "saved": True
    }
