import json, threading
from http.server import ThreadingHTTPServer
from urllib.request import urlopen
from urllib.error import HTTPError

import pytest

from jobfeed.feed import load, dedupe, fresher_feed, search, canonical_url, normalize_city, min_years

JOBS = load()


def test_min_years_edge_cases():
    assert min_years("0 to 1 year") == 0
    assert min_years("Freshers welcome") == 0
    assert min_years("Internship") == 0
    assert min_years("") is None and min_years(None) is None


def test_normalize_city_whitespace_and_aliases():
    assert normalize_city("  navi   MUMBAI ") == "Mumbai"
    assert normalize_city("Gurgaon") == "Gurugram"
    assert normalize_city("delhi") == normalize_city("New Delhi") == "New Delhi"


def test_canonical_url_keeps_real_params():
    assert canonical_url("HTTPS://Jobs.Example.com/7/?utm_source=x&id=3#top") == "https://jobs.example.com/7?id=3"


def test_dedupe_keeps_distinct_posts_with_same_title():
    a = {"company": "Acme", "title": "Data Analyst", "city": "Pune", "url": "https://x/1"}
    b = {"company": "Acme", "title": "Data Analyst", "city": "Pune", "url": "https://x/2"}
    assert len(dedupe([a, b])) == 2


def test_dataset_has_25_tracking_param_duplicates():
    assert len(JOBS) == 325
    assert len(dedupe(JOBS)) == 300


def test_fresher_feed_only_freshers_and_clean_cities():
    feed = fresher_feed(JOBS)
    assert feed and all(min_years(j["experience"]) <= 1 for j in feed)
    assert {j["city"] for j in feed} <= {"Pune", "Bengaluru", "New Delhi", "Mumbai", "Gurugram", "Hyderabad", "Remote"}


def test_search_city_and_query_newest_first():
    res = search(JOBS, city="pune", role_contains="ANALYST")
    assert res and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in res)
    dates = [j["posted_on"] for j in res]
    assert dates == sorted(dates, reverse=True)


def test_search_alias_city_and_fresher_toggle():
    assert search(JOBS, city="Bangalore") == search(JOBS, city="bengaluru")
    assert len(search(JOBS, fresher_only=False)) == 300 > len(search(JOBS))


def test_search_does_not_mutate_input():
    before = json.dumps(JOBS)
    search(JOBS, city="Delhi")
    assert json.dumps(JOBS) == before


@pytest.fixture(scope="module")
def base_url():
    from jobfeed.server import JobsHandler
    srv = ThreadingHTTPServer(("127.0.0.1", 0), JobsHandler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


def test_http_jobs_endpoint(base_url):
    with urlopen(f"{base_url}/jobs?city=Pune&q=analyst") as r:
        body = json.load(r)
        assert r.status == 200 and r.headers["X-Total-Count"] == str(len(body))
    assert body == search(JOBS, city="Pune", role_contains="analyst")


def test_http_unknown_path_404(base_url):
    with pytest.raises(HTTPError) as e:
        urlopen(f"{base_url}/nope")
    assert e.value.code == 404
