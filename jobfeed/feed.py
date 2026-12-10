"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
TRACKING_PARAMS = {"gclid", "fbclid"}
DEFAULT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "jobs.json")

def load(path=DEFAULT_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join((city or "").split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def canonical_url(url):
    """Lower-case scheme/host, drop utm_* and other tracking params, fragment and trailing slash."""
    if not url:
        return ""
    p = urlsplit(url.strip())
    query = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
             if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS]
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), urlencode(sorted(query)), ""))

def _key(job):
    fold = lambda s: " ".join((s or "").split()).casefold()
    return (fold(job.get("company")), fold(job.get("title")),
            normalize_city(job.get("city")).casefold(), canonical_url(job.get("url")))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city + link), ignoring case,
    city aliases and tracking params. Keeps the first copy."""
    seen, out = set(), []
    for j in jobs:
        k = _key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter the cleaned feed by city (alias/case-insensitive) and a title substring.
    Returns new dicts, newest first (ties broken by id)."""
    pool = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        want = normalize_city(city)
        pool = [j for j in pool if j["city"] == want]
    if role_contains and role_contains.strip():
        q = " ".join(role_contains.split()).casefold()
        pool = [j for j in pool if q in " ".join(j["title"].split()).casefold()]
    pool.sort(key=lambda j: j.get("id", ""))
    pool.sort(key=lambda j: j.get("posted_on", ""), reverse=True)
    return pool
