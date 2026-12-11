import httpx

from oura_analyzer.client import OuraAPIClient
from oura_analyzer.workouts import get_workouts


def test_workouts_fetches_all_pages_and_date_filters() -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if request.url.params.get("next_token") == "page-2":
            return httpx.Response(
                200,
                json={
                    "data": [
                        {
                            "day": "2026-10-02",
                            "activity": "cycling",
                            "calories": 240,
                        }
                    ]
                },
            )
        return httpx.Response(
            200,
            json={
                "data": [
                    {
                        "day": "2026-10-01",
                        "activity": "walking",
                        "calories": 120,
                    }
                ],
                "next_token": "page-2",
            },
        )

    transport = httpx.MockTransport(handler)
    with OuraAPIClient("test-token", transport=transport) as client:
        rows = get_workouts(
            client,
            start_date="2026-10-01",
            end_date="2026-10-31",
        )

    assert [row["activity"] for row in rows] == ["walking", "cycling"]
    assert requests[0].url.path == "/v2/usercollection/workout"
    assert requests[0].url.params["start_date"] == "2026-10-01"
    assert requests[0].url.params["end_date"] == "2026-10-31"
    assert requests[1].url.params["next_token"] == "page-2"


def test_normalize_for_workout_logger_keeps_only_essential_fields() -> None:
    from oura_analyzer.workouts import normalize_for_workout_logger

    result = normalize_for_workout_logger(
        {
            "id": "oura-123",
            "day": "2026-12-08",
            "activity": "walking",
            "start_datetime": "2026-12-09T01:00:00Z",
            "end_datetime": "2026-12-09T02:15:30Z",
            "distance": 6400,
            "calories": 500,
            "intensity": "moderate",
        },
        timezone_name="America/Los_Angeles",
    )

    assert result == {
        "source_record_id": "oura-123",
        "activity_type": "Walking",
        "local_date": "2026-12-08",
        "started_at": "2026-12-09T01:00:00+00:00",
        "timezone": "America/Los_Angeles",
        "duration_seconds": 4530,
        "distance_m": 6400.0,
    }
