# dateparser.py

import datetime as dt
import re

from dateutil.relativedelta import relativedelta

from pkgs.numconvert import numconvert

months = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}

weekdays = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
}

relative_delta = {
    "week": 0,
    "today": 0,
    "tomorrow": 1,
}


def parse_month(has_month, split_phrase, today):
    month = months[split_phrase[has_month]]

    try:
        specific_day = int(re.sub(r"\D", "", split_phrase[has_month + 1]))
    except IndexError:
        specific_day = None
    except ValueError:
        specific_day = None

    tdelta = (month - today.month + 12) % 12
    try:  # For dates with month + day `November 12th`
        return_date = today + relativedelta(months=tdelta)
        return_date = return_date.replace(day=specific_day)
        if return_date >= today:
            return return_date
        else:
            return_date += relativedelta(months=12)
            return return_date
    except ValueError:
        return None
    except TypeError:  # For dates with month `November`
        return None


def parse_relative(has_relative, split_phrase, today):
    valid_prefix = {"next": 7, "after": 1}  # Assume "next week", "after tomorrow".

    try:
        contains_prefix = split_phrase[has_relative - 1]
    except IndexError:
        contains_prefix = None

    tdelta = 0
    if contains_prefix in valid_prefix:
        tdelta += valid_prefix[contains_prefix]
    elif contains_prefix != "next" and split_phrase[has_relative] == "week":
        return None

    tdelta += relative_delta[split_phrase[has_relative]]

    return_date = today + dt.timedelta(tdelta)
    return return_date


def parse_weekday(has_weekday, split_phrase, today):
    for_future = split_phrase[has_weekday - 1] == "next"

    tdelta = (weekdays[split_phrase[has_weekday]] - today.weekday()) % 7
    if for_future:
        return_date = today + dt.timedelta(days=tdelta + 7)
        return return_date
    else:
        return_date = today + dt.timedelta(days=tdelta)
        return return_date


def parse_relative_date(has_relative, type, today):
    relative_date = has_relative.group(1)
    relative = numconvert(relative_date)
    if type == "day" and relative is not None:
        return_date = today + dt.timedelta(days=relative)
        return return_date
    elif type == "week" and relative is not None:
        return_date = today + dt.timedelta(weeks=relative)
        return return_date
    else:
        return None


# Regex capture groups
day_capture = r"in (\w+(?:\s+\w+)*) day"
week_capture = r"in (\w+(?:\s+\w+)*) week"


def traverse_dict(split_phrase, dict):
    if dict == months or dict == weekdays or dict == relative_delta:
        for i, item in enumerate(split_phrase):
            if item in dict:
                return i


def resolve_date(when_phrase, today) -> dt.date:
    split_phrase = when_phrase.split(" ")

    # Phrase Flags
    has_relative_day = re.search(day_capture, when_phrase)
    has_relative_week = re.search(week_capture, when_phrase)
    has_month = traverse_dict(split_phrase=split_phrase, dict=months)
    has_relative = traverse_dict(split_phrase=split_phrase, dict=relative_delta)
    has_weekday = traverse_dict(split_phrase=split_phrase, dict=weekdays)

    # Function Calls
    if has_relative_day is not None:
        return parse_relative_date(
            has_relative=has_relative_day,
            type="day",
            today=today,
        )
    elif has_relative_week is not None:  # Give it priority over the hard case
        return parse_relative_date(
            has_relative=has_relative_week,
            type="week",
            today=today,
        )
    elif has_month is not None:
        return parse_month(has_month=has_month, split_phrase=split_phrase, today=today)
    elif has_relative is not None:
        return parse_relative(
            has_relative=has_relative, split_phrase=split_phrase, today=today
        )
    elif has_weekday is not None:
        return parse_weekday(
            has_weekday=has_weekday, split_phrase=split_phrase, today=today
        )


if __name__ == "__main__":
    today = dt.date.today()
    # today = dt.date(2026, 11, 23)
    print(resolve_date("december 12", today))
