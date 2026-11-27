# llm.py
import os
from dataclasses import dataclass

from dotenv import load_dotenv
from google import genai

import config


@dataclass
class AskResult:
    content: str | None
    ok: bool = True
    error: int | None = None


load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI-API-KEY"))


def ask_model(prompt):
    response = client.models.generate_content(
        model=config.MODEL_NORMAL,
        contents=prompt,
    )
    return AskResult(content=response.text, ok=True, error=None)


if __name__ == "__main__":
    print(ask_model("How many r's are there in strawberry").content)
