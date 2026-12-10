# NOTES

1. **Broke:** `min_years` took the *last* number ("0-2 yrs" -> 2, "1-3 years" -> 3), so fresher posts were dropped. It now takes the smallest number.
2. **Broke:** `normalize_city` looked up aliases with the raw string ("Bangalore", "Gurgaon", "Delhi" never matched). It now does a case-insensitive lookup with whitespace collapsed.
3. **Broke:** `dedupe` was case-sensitive and blind to `?utm_source=feed`. The key is now (company, title, normalized city, canonical URL), all case-folded. The URL drops `utm_*`, `gclid` and `fbclid`.
4. **Judgment call:** company+title+city alone would drop 94 posts, but only 25 are real repeats (J301–J325, same link plus a utm tag). The rest are different posts with other dates or experience, so I kept the URL in the key: 325 posts become 300, and the fresher feed goes from 132 to 206.
5. **Also broke:** plain `pytest -q` couldn't import `jobfeed`, so I added `pytest.ini` (`pythonpath = .`). `load()` now resolves `data/jobs.json` from the package, not the cwd.
6. **Added (backend):** `search(jobs, city, role_contains, fresher_only=True)`, newest first, ties by id. `GET /jobs?city=Pune&q=analyst` uses only the stdlib (`python -m jobfeed.server`). Live on Vercel: https://job-feed-starter-virid.vercel.app/jobs?city=Pune&q=analyst. 11 more tests in `tests/test_search.py`, original tests untouched.
7. **Threw away:** FastAPI/Flask (a dependency for one route) and a JSON envelope. The response is a plain list with an `X-Total-Count` header.
8. **Not fixed:** 17 "Senior Software Engineer" posts say "Fresher" in the data and still show up. "Navi Mumbai" -> "Mumbai" is kept as given, though they're different cities. No pagination or rate limiting.
