from typing import Optional

from google import genai

MODEL = "gemini-3.1-flash-lite-preview"


def get_answer(prompt: str, api_key: str) -> Optional[str]:
    """Send a prompt to Gemini and return the generated text.

    Args:
        prompt: The full prompt to send.
        api_key: Gemini API key provided by the caller.

    Returns:
        The model's text response, or ``None`` on failure.
    """
    client = genai.Client(api_key=api_key)

    try:
        resp = client.models.generate_content(model=MODEL, contents=prompt)
        return getattr(resp, "text", None)

    except Exception as e:
        print(f"[Gemini error] {e}")
        return None
