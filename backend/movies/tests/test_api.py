import pytest
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


def test_create_viewer():
    response = APIClient().post("/api/viewers", {"name": "Arsen"}, format="json")
    assert response.status_code == 201
    assert len(response.json()["id"]) == 36


@pytest.mark.parametrize("header", [None, "not-a-uuid", "00000000-0000-0000-0000-000000000000"])
def test_viewer_header_is_required(catalogue, header):
    client = APIClient()
    if header:
        client.credentials(HTTP_X_USER_ID=header)
    assert client.get("/api/feed/next").status_code in (401, 403)


def test_rating_flow_updates_feed_and_likes(api, catalogue):
    first = api.get("/api/feed/next").json()
    assert {"id", "title", "genres", "reason"} <= first.keys()

    assert api.post("/api/ratings", {"movie": first["id"], "value": 1}, format="json").status_code == 204
    assert api.get("/api/feed/next").json()["id"] != first["id"]
    assert [m["id"] for m in api.get("/api/me/liked").json()] == [first["id"]]


def test_rating_again_overwrites(api, catalogue):
    movie_id = catalogue["Alien"].id
    api.post("/api/ratings", {"movie": movie_id, "value": 1}, format="json")
    api.post("/api/ratings", {"movie": movie_id, "value": -1}, format="json")
    assert api.get("/api/me/liked").json() == []


def test_invalid_rating(api, catalogue):
    assert api.post("/api/ratings", {"movie": catalogue["Alien"].id, "value": 5}, format="json").status_code == 400
    assert api.post("/api/ratings", {"movie": 99999, "value": 1}, format="json").status_code == 400


def test_feed_is_empty_after_everything_is_rated(api, catalogue):
    for movie in catalogue.values():
        api.post("/api/ratings", {"movie": movie.id, "value": 0}, format="json")
    assert api.get("/api/feed/next").status_code == 204


def test_recommendations_endpoint(api, catalogue):
    api.post("/api/ratings", {"movie": catalogue["Toy Story"].id, "value": 1}, format="json")
    recs = api.get("/api/me/recommendations").json()
    assert recs[0]["title"] == "Up"
    assert recs[0]["reason"] == "You like animation"
