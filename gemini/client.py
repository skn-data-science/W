from google import genai
from google.genai.errors import APIError, ClientError, ServerError

MODEL = "gemini-3.1-flash-lite-preview"


class GeminiError(Exception):
    """Base exception for Gemini client failures."""


class MissingGeminiAPIKeyError(GeminiError):
    """Raised when the caller did not provide a Gemini API key."""


class InvalidGeminiAPIKeyError(GeminiError):
    """Raised when Gemini rejects the provided API key."""


class GeminiRequestError(GeminiError):
    """Raised when Gemini cannot complete the request."""


def get_answer(prompt: str, api_key: str | None) -> str:
    """Send a prompt to Gemini and return the generated text.

    Args:
        prompt: The full prompt to send.
        api_key: Gemini API key provided by the caller.

    Returns:
        The model's text response.
    """
    clean_api_key = (api_key or "").strip()
    if not clean_api_key:
        raise MissingGeminiAPIKeyError("Gemini API key is required.")

    try:
        client = genai.Client(api_key=clean_api_key)
        resp = client.models.generate_content(model=MODEL, contents=prompt)
    except ValueError as exc:
        # The SDK raises ValueError before the request when auth is missing.
        if "No API key was provided" in str(exc):
            raise MissingGeminiAPIKeyError("Gemini API key is required.") from exc
        raise GeminiRequestError("Failed to initialize Gemini client.") from exc
    except ClientError as exc:
        print(f"[Gemini client error] {exc}")
        if exc.code in {401, 403} or exc.status in {
            "UNAUTHENTICATED",
            "PERMISSION_DENIED",
        }:
            raise InvalidGeminiAPIKeyError(
                "Gemini API key is invalid or unauthorized."
            ) from exc
        raise GeminiRequestError(exc.message or "Gemini rejected the request.") from exc
    except ServerError as exc:
        print(f"[Gemini server error] {exc}")
        raise GeminiRequestError("Gemini service is temporarily unavailable.") from exc
    except APIError as exc:
        print(f"[Gemini API error] {exc}")
        raise GeminiRequestError(exc.message or "Gemini API request failed.") from exc
    except Exception as exc:  # noqa: BLE001
        print(f"[Gemini unexpected error] {exc}")
        raise GeminiRequestError("Unexpected Gemini error.") from exc

    answer = getattr(resp, "text", None)
    if not answer:
        raise GeminiRequestError("Gemini returned an empty response.")
    return answer
