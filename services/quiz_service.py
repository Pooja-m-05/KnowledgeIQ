
import json
import re

from database.crud import get_document_by_id
from services.search_service import get_all_document_chunks
from services.gemini_service import generate_response


def extract_json_response(response):
    """Extract valid JSON from Gemini's response."""

    if not response or not isinstance(response, str):
        raise ValueError("Gemini returned an empty response.")

    cleaned_response = response.strip()

    cleaned_response = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned_response,
        flags=re.IGNORECASE
    )

    cleaned_response = re.sub(
        r"\s*```$",
        "",
        cleaned_response
    )

    start_index = cleaned_response.find("{")
    end_index = cleaned_response.rfind("}")

    if start_index == -1 or end_index == -1:
        raise ValueError("No valid JSON object found in Gemini response.")

    json_text = cleaned_response[start_index:end_index + 1]

    try:
        return json.loads(json_text)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Could not parse Gemini JSON response: {error}"
        )


def validate_quiz_questions(questions, expected_count):
    """Validate generated questions, options and answers."""

    if not isinstance(questions, list):
        raise ValueError("Questions must be provided as a list.")

    if len(questions) != expected_count:
        raise ValueError(
            f"Expected {expected_count} questions, "
            f"but received {len(questions)}."
        )

    validated_questions = []

    for index, question_data in enumerate(questions, start=1):

        if not isinstance(question_data, dict):
            raise ValueError(f"Question {index} has an invalid format.")

        question = question_data.get("question")
        options = question_data.get("options")
        correct_answer = question_data.get("correct_answer")
        explanation = question_data.get("explanation", "")

        if not isinstance(question, str) or not question.strip():
            raise ValueError(f"Question {index} has no question text.")

        if not isinstance(options, dict):
            raise ValueError(f"Question {index} has invalid options.")

        required_options = ["A", "B", "C", "D"]

        if set(options.keys()) != set(required_options):
            raise ValueError(
                f"Question {index} must contain options A, B, C and D."
            )

        for option_key in required_options:
            option_value = options.get(option_key)

            if not isinstance(option_value, str) or not option_value.strip():
                raise ValueError(
                    f"Question {index}, option {option_key} is empty."
                )

        if correct_answer not in required_options:
            raise ValueError(
                f"Question {index} has an invalid correct answer."
            )

        if not isinstance(explanation, str):
            raise ValueError(
                f"Question {index} has an invalid explanation."
            )

        validated_questions.append({
            "question_number": index,
            "question": question.strip(),
            "options": {
                key: options[key].strip()
                for key in required_options
            },
            "correct_answer": correct_answer,
            "explanation": explanation.strip()
        })

    return validated_questions


def generate_document_quiz(
    document_id,
    user_id,
    num_questions=5,
    difficulty="Medium"
):
    """Generate a multiple-choice quiz from an uploaded document."""

    # Step 1: Validate quiz settings.
    if (
        not isinstance(num_questions, int)
        or isinstance(num_questions, bool)
        or not 1 <= num_questions <= 20
    ):
        raise ValueError(
            "Number of questions must be between 1 and 20."
        )

    allowed_difficulties = ["Easy", "Medium", "Hard"]

    if difficulty not in allowed_difficulties:
        raise ValueError(
            "Difficulty must be Easy, Medium or Hard."
        )

    # Step 2: Check whether the document exists.
    document = get_document_by_id(document_id)

    if document is None:
        raise ValueError("Document not found.")

    # Step 3: Verify document ownership.
    if document.user_id != user_id:
        raise PermissionError(
            "You do not have permission to access this document."
        )

    # Step 4: Retrieve document chunks from Qdrant.
    chunks = get_all_document_chunks(document_id)

    if not chunks:
        raise ValueError(
            "No document content found. Please process the document first."
        )

    # Step 5: Combine document content.
    document_context = "\n\n".join(
        chunk["text"]
        for chunk in chunks
        if chunk.get("text")
    )

    if not document_context.strip():
        raise ValueError("The document does not contain readable text.")

    # Step 6: Prepare Gemini prompt.
    prompt = f"""
You are an educational quiz generator.

Generate exactly {num_questions} multiple-choice questions
using ONLY the document content provided below.

Difficulty: {difficulty}

Requirements:
1. Every question must be based on the document.
2. Each question must have exactly four options.
3. Use option labels A, B, C and D.
4. Only one option must be correct.
5. Avoid duplicate questions.
6. Make incorrect options realistic and relevant.
7. Provide a short explanation for each correct answer.
8. Do not use outside knowledge.
9. Do not invent information.
10. Return valid JSON only.

Required JSON format:

{{
    "questions": [
        {{
            "question": "Question text",
            "options": {{
                "A": "First option",
                "B": "Second option",
                "C": "Third option",
                "D": "Fourth option"
            }},
            "correct_answer": "A",
            "explanation": "Explanation based on the document."
        }}
    ]
}}

DOCUMENT CONTENT:

{document_context}
"""

    # Step 7: Generate questions using Gemini.
    gemini_response = generate_response(prompt)

    # Step 8: Convert response into JSON.
    quiz_data = extract_json_response(gemini_response)

    # Step 9: Validate generated questions.
    questions = validate_quiz_questions(
        quiz_data.get("questions"),
        num_questions
    )

    # Step 10: Extract filename from file path.
    document_name = document.file_path.replace("\\", "/").split("/")[-1]

    # Step 11: Return quiz.
    return {
        "document_id": document_id,
        "document_name": document_name,
        "difficulty": difficulty,
        "total_questions": len(questions),
        "questions": questions
    }
