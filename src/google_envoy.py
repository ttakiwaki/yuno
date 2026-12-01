# google_envoy.py

import datetime as dt
import re

from google.auth.transport.requests import AuthorizedSession
from google.oauth2 import service_account

import config
from combiner import payload_combiner

BASE = "https://www.googleapis.com/calendar/v3"
key_path = config.SERVICE_ACCOUNT_KEY
calendar_id = config.CALENDAR_ID

SCOPES = ["https://www.googleapis.com/auth/calendar.events"]
credentials = service_account.Credentials.from_service_account_file(
    key_path, scopes=SCOPES
)
session = AuthorizedSession(credentials=credentials)


def build_envoy(payload, when_phrase) -> dict:
    build_date = dt.date.fromisoformat(payload["date"])
    if payload["time"] is None:  # Case: All day event
        envoy_payload = {
            "summary": payload["title"],
            "description": f"Booked from: {when_phrase}",
            "start": {"date": payload["date"]},
            "end": {"date": dt.date.isoformat(build_date + dt.timedelta(days=1))},
        }
        return envoy_payload
    else:  # Case: Set time event
        build_time = dt.time.fromisoformat(payload["time"])
        build_datetime = dt.datetime.combine(build_date, build_time)
        envoy_payload = {
            "summary": payload["title"],
            "description": f"Booked from: {when_phrase}",
            "start": {
                "dateTime": dt.datetime.isoformat(build_datetime),
                "timeZone": "America/Vancouver",
            },
            "end": {
                "dateTime": dt.datetime.isoformat(
                    build_datetime + dt.timedelta(minutes=payload["duration_minutes"])
                ),
                "timeZone": "America/Vancouver",
            },
        }
        return envoy_payload


def create_event(payload, when_phrase) -> str | None:
    body = build_envoy(payload=payload, when_phrase=when_phrase)
    response = session.post(
        f"{BASE}/calendars/{calendar_id}/events",
        params={"sendUpdates": "none"},
        json=body,
    )
    if response.status_code == 200:
        return response.json()["id"]
    else:
        print(response.status_code)
        print(response.json())
        return None


def get_event(event_id) -> dict:
    response = session.get(f"{BASE}/calendars/{calendar_id}/events/{event_id}")
    return response.json()


if __name__ == "__main__":
    when_phrase = "tomorrow at 3 pm"
    payload = payload_combiner(
        title="dentist",
        when_phrase=when_phrase,
        duration_minutes=None,
        today=dt.date(2026, 11, 23),
    )

    id = create_event(payload, when_phrase)
    print(get_event(id))
