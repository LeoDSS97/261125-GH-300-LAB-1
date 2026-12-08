import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    original_participants = {
        name: activity["participants"][:]
        for name, activity in activities.items()
    }

    with TestClient(app) as test_client:
        yield test_client

    for name, participants in original_participants.items():
        activities[name]["participants"][:] = participants


def test_home_redirects_to_activity_page(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_static_page_and_javascript_are_served(client):
    page_response = client.get("/static/index.html")
    script_response = client.get("/static/app.js")

    assert page_response.status_code == 200
    assert 'id="activities-list"' in page_response.text
    assert script_response.status_code == 200
    assert "participant-list" in script_response.text


def test_get_activities_returns_activity_details_and_participants(client):
    response = client.get("/activities")

    assert response.status_code == 200
    payload = response.json()
    assert "Chess Club" in payload
    assert payload["Chess Club"]["participants"]
    assert payload["Chess Club"]["max_participants"] > len(
        payload["Chess Club"]["participants"]
    )


def test_signup_adds_participant_and_returns_remaining_seats(client):
    activity_name = "Chess Club"
    email = "new.student@example.com"
    activity = activities[activity_name]
    original_count = len(activity["participants"])

    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    assert response.status_code == 200
    assert email in response.json()["message"]
    assert response.json()["spots_left"] == (
        activity["max_participants"] - original_count - 1
    )

    activities_response = client.get("/activities")
    assert email in activities_response.json()[activity_name]["participants"]


def test_signup_rejects_duplicate_email(client):
    activity_name = "Chess Club"
    email = "repeat.student@example.com"
    url = f"/activities/{activity_name}/signup"

    first_response = client.post(url, params={"email": email})
    duplicate_response = client.post(url, params={"email": email})

    assert first_response.status_code == 200
    assert duplicate_response.status_code == 400
    assert duplicate_response.json()["detail"] == (
        "El estudiante ya está inscrito en esta actividad"
    )
    assert activities[activity_name]["participants"].count(email) == 1


def test_signup_rejects_full_activity(client):
    activity_name = "Chess Club"
    activity = activities[activity_name]
    activity["participants"][:] = [
        f"student{index}@example.com"
        for index in range(activity["max_participants"])
    ]

    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": "new.student@example.com"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "La actividad está completa"
    assert len(activity["participants"]) == activity["max_participants"]


def test_signup_returns_not_found_for_unknown_activity(client):
    response = client.post(
        "/activities/Unknown%20Club/signup",
        params={"email": "student@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "No se encontró la actividad"


def test_signup_requires_email(client):
    response = client.post("/activities/Chess%20Club/signup")

    assert response.status_code == 422
