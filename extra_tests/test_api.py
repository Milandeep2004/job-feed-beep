import pytest
pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi.testclient import TestClient
from app import app

c = TestClient(app)

def test_jobs_endpoint_filters():
    r = c.get("/jobs", params={"city": "pune", "q": "analyst"})
    assert r.status_code == 200
    body = r.json()
    assert body["count"] == len(body["jobs"]) > 0
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in body["jobs"])
    dates = [j["posted_on"] for j in body["jobs"]]
    assert dates == sorted(dates, reverse=True)

def test_no_filters_and_empty_result():
    assert c.get("/jobs").json()["count"] > 0
    assert c.get("/jobs", params={"city": "Atlantis"}).json() == {"count": 0, "jobs": []}


def test_fresher_only_false_returns_more():
    default = c.get("/jobs").json()["count"]
    everyone = c.get("/jobs", params={"fresher_only": "false"}).json()["count"]
    assert everyone > default

def test_alias_city_query_matches_normalised_city():
    jobs = c.get("/jobs", params={"city": "bangalore"}).json()["jobs"]
    assert jobs and all(j["city"] == "Bengaluru" for j in jobs)

def test_only_fresher_posts_by_default():
    from jobfeed.feed import is_fresher
    assert all(is_fresher(j) for j in c.get("/jobs").json()["jobs"])

def test_healthz():
    assert c.get("/healthz").json() == {"ok": True}
