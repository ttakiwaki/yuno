# llm.py

import json
from dataclasses import dataclass
from datetime import date
from time import sleep

from google import genai
from google.genai import errors

import config


@dataclass
class AskResult:
    content: str | None
    ok: bool = True
    error: int | None = None


# Request information
count_backup = 0
count_normal = 0
count_escalate = 0

count_firings = 0
request_date = date.today().isoformat()


def load_json():
    global count_backup
    global count_escalate
    global count_normal
    global count_firings

    PATH = config.TEST_PATH / "req_history.json"
    try:
        with open(PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            if data["request_date"] == request_date:
                count_backup = data["count_backup"]
                count_normal = data["count_normal"]
                count_escalate = data["count_escalate"]
                count_firings = data["count_firings"]
                return
    except FileNotFoundError:
        return


def save_json():
    PATH = config.TEST_PATH / "req_history.json"
    data = {
        "count_backup": count_backup,
        "count_normal": count_normal,
        "count_escalate": count_escalate,
        "count_firings": count_firings,
        "request_date": request_date,
    }

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
        return


# Initialize client
client = genai.Client(api_key=config.GEMINI_API_KEY)
load_json()


def ask_model(prompt, model):
    global count_backup
    global count_escalate
    global count_normal

    match model:
        case config.MODEL_BACKUP:
            count_backup += 1
        case config.MODEL_ESCALATE:
            count_escalate += 1
        case _:
            count_normal += 1
    save_json()

    try:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
        )
        return AskResult(content=response.text, ok=True, error=None)
    except ValueError:  # When response has empty text
        return AskResult(content=None, ok=False, error=None)
    except errors.APIError as e:
        return AskResult(content=None, ok=False, error=e.code)


def llm_orchestrator(prompt, model=config.MODEL_NORMAL):
    result = ask_model(prompt=prompt, model=model)
    if result.ok or (
        not result.ok and result.error != 429 and result.error not in range(500, 600)
    ):
        return result
    else:
        sleep(0.3)
        second_result = ask_model(prompt=prompt, model=model)
        if second_result.ok:
            return second_result
        elif config.AUTO_FALLBACK:
            return ask_model(prompt=prompt, model=config.MODEL_BACKUP)
        else:
            return second_result


if __name__ == "__main__":
    print(
        llm_orchestrator(
            prompt="how does the production way train turn around (3 sentences max)",
            model=config.MODEL_NORMAL,
        )
    )
