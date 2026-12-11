"""Helpers for retrieving Oura workout documents."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import date
from typing import Any

from oura_analyzer.client import OuraAPIClient

WORKOUT_ENDPOINT = "/usercollection/workout"


def iter_workouts(
    client: OuraAPIClient,
    *,
    start_date: date | str | None = None,
    end_date: date | str | None = None,
) -> Iterator[dict[str, Any]]:
    """Yield workout documents for an optional inclusive date range.

    Results are streamed page-by-page and remain in memory; this helper does
    not write API data to disk.
    """
    yield from client.iter_documents(
        WORKOUT_ENDPOINT,
        start_date=start_date,
        end_date=end_date,
    )


def get_workouts(
    client: OuraAPIClient,
    *,
    start_date: date | str | None = None,
    end_date: date | str | None = None,
) -> list[dict[str, Any]]:
    """Return workout documents for an optional inclusive date range."""
    return list(iter_workouts(client, start_date=start_date, end_date=end_date))


def normalize_for_workout_logger(
    record: dict[str, Any],
    *,
    timezone_name: str = "America/Los_Angeles",
) -> dict[str, Any]:
    """Reduce an Oura workout to the small field set accepted by Workout Logger."""
    from datetime import datetime
    from zoneinfo import ZoneInfo

    source_record_id = record.get("id")
    if not source_record_id:
        raise ValueError("Oura workout is missing its stable id.")

    zone = ZoneInfo(timezone_name)
    started_raw = record.get("start_datetime")
    ended_raw = record.get("end_datetime")
    started = None
    local_date = record.get("day")

    if started_raw:
        started = datetime.fromisoformat(started_raw.replace("Z", "+00:00"))
        if started.tzinfo is None:
            raise ValueError(f"Oura start_datetime must include a timezone: {started_raw}")
        local_date = started.astimezone(zone).date().isoformat()

    if not local_date:
        raise ValueError(f"Oura workout {source_record_id} has no usable date.")

    duration_seconds = None
    if started is not None and ended_raw:
        ended = datetime.fromisoformat(ended_raw.replace("Z", "+00:00"))
        if ended.tzinfo is None:
            raise ValueError(f"Oura end_datetime must include a timezone: {ended_raw}")
        duration_seconds = max(0, int((ended - started).total_seconds()))

    activity = record.get("activity") or record.get("label") or "Workout"
    distance = record.get("distance")

    return {
        "source_record_id": str(source_record_id),
        "activity_type": str(activity).replace("_", " ").title(),
        "local_date": local_date,
        "started_at": started.isoformat() if started else None,
        "timezone": timezone_name if started else None,
        "duration_seconds": duration_seconds,
        "distance_m": float(distance) if distance is not None else None,
    }
