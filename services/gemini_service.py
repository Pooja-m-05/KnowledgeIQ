
from google import genai

from config import GEMINI_API_KEY, GEMINI_MODEL


# Initialize Gemini client
client = genai.Client(
    api_key=GEMINI_API_KEY
)


def generate_response(prompt):
    """
    Generate an AI response using the Gemini API.
    """

    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        return response.text.strip()

    except Exception as error:
        raise RuntimeError(
            f"Gemini response generation failed: {error}"
        ) from error


print("KnowledgeIQ Gemini service loaded successfully!")
