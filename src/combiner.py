# combiner.py

from datetime import time

from pkgs.dateparser import resolve_date
from pkgs.timeparser import resolve_time


def payload_combiner(title, when_phrase, duration_minutes, today) -> dict | None:
    payload_date = resolve_date(when_phrase=when_phrase, today=today)
    payload_time = resolve_time(when_phrase=when_phrase)

    if payload_date is None:
        return None

    if payload_time is None:
        payload_time = time(hour=9)

    if duration_minutes is None:
        duration_minutes = 60
    elif duration_minutes > 1440 or duration_minutes <= 0:
        return None

    return {
        "title": title,
        "date": payload_date.isoformat(),
        "time": payload_time.strftime("%H:%M") if duration_minutes < 1440 else None,
        "duration_minutes": duration_minutes,
    }
