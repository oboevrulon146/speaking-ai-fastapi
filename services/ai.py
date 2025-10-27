import base64
import logging

from google import genai
from google.genai import types

logger = logging.getLogger("root")


def load_audio_base64(audio_path: str) -> str:
    with open(audio_path, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode("utf-8")


def send_to_gemini(
        api_key: str,
        audio_base64: str,
        prompt: str,
        model: str = "gemini-2.0-flash"
):
    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=model,
        contents=[
            types.Content(
                role="user",
                parts=[
                    types.Part(
                        inline_data=types.Blob(
                            mime_type="audio/ogg",
                            data=audio_base64
                        )
                    ),
                    types.Part(
                        text=prompt
                    ),
                ]
            )
        ]
    )
    try:
        text = response.candidates[0].content.parts[0].text
    except (AttributeError, IndexError):
        text = ""

    return text


def send_to_gemini_chat(
        api_key: str,
        prompt: str,
        model: str = "gemini-2.0-flash"
):
    client = genai.Client(api_key=api_key)

    kwargs = {
        "model": model,
        "contents": [
            types.Content(
                role="user",
                parts=[types.Part(text=prompt)]
            )
        ]
    }

    response = client.models.generate_content(**kwargs)

    try:
        text = response.candidates[0].content.parts[0].text
    except (AttributeError, IndexError):
        text = ""

    return text
