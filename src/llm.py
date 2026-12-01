# llm.py
from dataclasses import dataclass

from google import genai

import config


@dataclass
class AskResult:
    content: str | None
    ok: bool = True
    error: int | None = None


client = genai.Client(api_key=config.GEMINI_API_KEY)


def ask_model(prompt):
    response = client.models.generate_content(
        model=config.MODEL_NORMAL,
        contents=prompt,
    )
    return AskResult(content=response.text, ok=True, error=None)


if __name__ == "__main__":
    print(ask_model("who is json").content)
