"""Fetch cultural events from the Open Agenda API (OpenDataSoft)."""

import json
import time
from datetime import datetime, timedelta

import httpx
from bs4 import BeautifulSoup

from app.config import (
    OPEN_AGENDA_BASE_URL,
    OPEN_AGENDA_CITY,
    OPEN_AGENDA_LIMIT,
    EVENTS_RAW_PATH,
    EVENTS_PROCESSED_PATH,
    DATA_DIR,
)


def _strip_html(text: str | None) -> str:
    if not text:
        return ""
    return BeautifulSoup(text, "html.parser").get_text(separator=" ", strip=True)


def _fetch_page(offset: int, limit: int, city: str, date_min: str) -> list[dict]:
    params = {
        "select": ",".join([
            "title_fr", "description_fr", "longdescription_fr",
            "location_name", "location_address", "location_city",
            "location_postalcode", "location_region",
            "daterange_fr", "firstdate_begin", "lastdate_end",
            "keywords_fr", "conditions_fr",
            "attendancemode", "canonicalurl", "uid",
        ]),
        "where": f'location_city="{city}" AND lastdate_end>="{date_min}"',
        "order_by": "firstdate_begin DESC",
        "limit": min(limit, 100),
        "offset": offset,
    }
    resp = httpx.get(OPEN_AGENDA_BASE_URL, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return data.get("results", [])


def fetch_events(city: str | None = None, max_events: int | None = None) -> list[dict]:
    city = city or OPEN_AGENDA_CITY
    max_events = max_events or OPEN_AGENDA_LIMIT
    date_min = (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d")

    all_events = []
    offset = 0
    page_size = 100

    while len(all_events) < max_events:
        remaining = max_events - len(all_events)
        page = _fetch_page(offset, min(page_size, remaining), city, date_min)
        if not page:
            break
        all_events.extend(page)
        offset += len(page)
        if len(page) < page_size:
            break
        time.sleep(0.3)

    return all_events


def process_events(raw_events: list[dict]) -> list[dict]:
    seen_uids = set()
    processed = []

    for event in raw_events:
        uid = event.get("uid", "")
        if uid in seen_uids:
            continue
        seen_uids.add(uid)

        title = event.get("title_fr", "") or ""
        description = event.get("description_fr", "") or ""
        long_desc = _strip_html(event.get("longdescription_fr", ""))

        if not title and not description and not long_desc:
            continue

        # Use long description if available, otherwise short description
        best_description = long_desc if long_desc else description

        keywords = event.get("keywords_fr", "")
        if isinstance(keywords, list):
            keywords = ", ".join(keywords)

        processed.append({
            "title": title,
            "description": best_description,
            "daterange": event.get("daterange_fr", "") or "",
            "date_start": event.get("firstdate_begin", "") or "",
            "date_end": event.get("lastdate_end", "") or "",
            "location_name": event.get("location_name", "") or "",
            "location_address": event.get("location_address", "") or "",
            "location_city": event.get("location_city", "") or "",
            "location_postalcode": event.get("location_postalcode", "") or "",
            "location_region": event.get("location_region", "") or "",
            "category": event.get("attendancemode", "") or "",
            "keywords": keywords or "",
            "conditions": event.get("conditions_fr", "") or "",
            "url": event.get("canonicalurl", "") or "",
            "uid": uid,
        })

    return processed


def fetch_and_save_events(
    city: str | None = None, max_events: int | None = None
) -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Fetching events from Open Agenda (city={city or OPEN_AGENDA_CITY}) ...")
    raw = fetch_events(city, max_events)
    print(f"  Fetched {len(raw)} raw events")

    with open(EVENTS_RAW_PATH, "w") as f:
        json.dump(raw, f, ensure_ascii=False, indent=2)

    processed = process_events(raw)
    print(f"  Processed {len(processed)} events (after dedup + cleaning)")

    with open(EVENTS_PROCESSED_PATH, "w") as f:
        json.dump(processed, f, ensure_ascii=False, indent=2)

    return len(processed)


if __name__ == "__main__":
    fetch_and_save_events()
