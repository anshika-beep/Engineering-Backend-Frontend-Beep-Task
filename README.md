# job-feed (Beep hiring task, backend track)

**Live API:** https://job-feed-starter-virid.vercel.app/jobs?city=Pune&q=analyst

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed and serves it over HTTP.

## Run

```bash
pip install pytest && pytest -q          # 14 tests: the 3 originals + 11 new ones
python -m jobfeed.server                 # http://localhost:8000/jobs?city=Pune&q=analyst
```

No runtime dependencies beyond the Python standard library (3.9+).

## API

`GET /jobs` returns a JSON list of posts sorted newest first, with an `X-Total-Count` header.

| param | meaning |
|---|---|
| `city` | case-insensitive, aliases understood (`bangalore` = `Bengaluru`, `gurgaon` = `Gurugram`) |
| `q` | case-insensitive substring of the job title |
| `fresher_only` | default `true`; `false` returns every de-duplicated post |

```python
from jobfeed.feed import load, search
search(load(), city="Pune", role_contains="analyst")
```

## Deploy (Vercel)

Live at https://job-feed-starter-virid.vercel.app/jobs. `api/jobs.py` wraps the same stdlib handler as a Vercel Python function, and `vercel.json` rewrites `/jobs` to `/api/jobs`. To redeploy, run `vercel --prod` from the repo root.

See `NOTES.md` for what broke and what changed, and `PROMPTS.md` for the AI prompts I used.
