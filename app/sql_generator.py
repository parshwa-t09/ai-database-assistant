import os
import json

from google import genai
from google.genai import types

from app.prompt_builder import build_system_prompt
from app.response_models import SQLResponse


def generate_sql(question: str):

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    system_prompt = build_system_prompt()

    system_prompt += """
    Allowed statuses: success, clarification, rejected.
    If status is not success, return an empty SQL string.
    """

    with genai.Client(
        api_key=os.environ["GEMINI_API_KEY"]
    ) as client:

        response = client.models.generate_content(
            model=os.environ["GEMINI_MODEL"],
            contents=question,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0,
                response_mime_type="application/json",
                response_json_schema=(
                    SQLResponse.model_json_schema()
                )
            )
        )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    result = SQLResponse.model_validate_json(
        response.text
    )

    return result


if __name__ == "__main__":

    question = input("Enter your business question: ")

    try:
        result = generate_sql(question)

        print("\nGenerated response:")

        print(json.dumps(
            result.model_dump(),
            indent=4
        ))

    except Exception as e:
        print("Generation failed.")
        print("Error:", type(e).__name__)