# timeparser.py

import re
from datetime import time

from pkgs.numconvert import numconvert

time_phrases = {
    "breakfast": 8,
    "morning": 9,
    "noon": 12,
    "midday": 12,
    "lunch": 12,
    "lunchtime": 12,
    "afternoon": 14,
    "dinner": 18,
    "evening": 18,
    "night": 20,
    "midnight": 0,
}


def parse_tphrase(has_tphrase, split_phrase):
    return time(hour=time_phrases[split_phrase[has_tphrase]])


def hour_twelve(meridiem, minute):
    if meridiem == "am":
        return time(hour=0, minute=minute)
    else:
        return time(hour=12, minute=minute)


def parse_digital(has_digital):
    hour = int(has_digital.group(1))
    minute = int(has_digital.group(2))
    meridiem = has_digital.group(3)

    if hour > 12 and meridiem:
        return None
    elif hour == 12:
        return hour_twelve(meridiem, minute)
    else:
        return time(hour=hour + 12 if meridiem == "pm" else hour, minute=minute)


def parse_spoken(has_spoken):
    hour = numconvert(has_spoken.group(1).split()[0])
    meridiem = has_spoken.group(2)

    if hour is None or (hour > 12 and meridiem):
        return None

    # Check for 'oh' -> implies zero"
    minute = 0
    split_minute = has_spoken.group(1).split()[1:]
    if len(split_minute) == 0:
        minute = 0
    else:
        try:
            if split_minute[0] == "oh":
                minute = numconvert(split_minute[1])
            else:
                minute = numconvert(" ".join(has_spoken.group(1).split()[1:]))
        except IndexError:
            minute = numconvert(" ".join(has_spoken.group(1).split()[1:]))

    if minute is None:
        return

    if hour == 12:
        return hour_twelve(meridiem, minute)
    else:
        return time(hour=hour + 12 if meridiem == "pm" else hour, minute=minute)


# Regex capture groups
spoken_time = r"at (\w+(?:\s+\w+)*)\s*(pm|am)"
digital_time = r"(\d{1,2}):(\d{2})\s*(pm|am)?"


def traverse_dict(split_phrase, dict):
    if dict == time_phrases:
        for i, item in enumerate(split_phrase):
            if item in dict:
                return i


def resolve_time(when_phrase) -> time:
    split_phrase = when_phrase.split(" ")

    # Phrase Flags
    has_digital = re.search(digital_time, when_phrase)
    has_spoken = re.search(spoken_time, when_phrase)
    has_tphrase = traverse_dict(split_phrase=split_phrase, dict=time_phrases)

    try:
        if has_digital is not None:
            return parse_digital(has_digital=has_digital)
        elif has_spoken is not None:
            return parse_spoken(has_spoken=has_spoken)
        elif has_tphrase is not None:
            return parse_tphrase(has_tphrase=has_tphrase, split_phrase=split_phrase)
    except ValueError:
        return None


if __name__ == "__main__":
    print(resolve_time("at three pm"))
