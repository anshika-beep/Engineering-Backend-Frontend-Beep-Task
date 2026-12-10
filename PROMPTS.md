# Prompts used

I gave these to the AI agent one at a time, in order. Each prompt says what done looks like and how to check it, and names the likely mistakes so the agent can't quietly skip a step.

**1. Recon (no code changes)**
> You are working in a small Python repo, job-feed-starter. Read README.md, ISSUE.md, jobfeed/feed.py and tests/test_feed.py first, then run `pytest -q` and paste the exact failures.
> Profile data/jobs.json. List every distinct `experience` string and every city spelling, the URL variants (query params), and how many posts look duplicated.
> Do not edit any file in this step. End with a short list of the bugs and data quirks you found, each with an example from the data.

**2. Fix the three failing tests**
> Make the 3 failing tests pass. Do not touch anything in tests/, and do not rename functions or change their signatures, because hidden tests import them.
> Fix root causes, not test cases:
> - `min_years` must return the lowest number in a range ("0-2 yrs" -> 0).
> - City alias lookup must ignore case and whitespace.
> - `dedupe` must ignore case, city aliases and tracking params like `utm_*`.
>
> Before you settle the dedupe key, count how many posts it drops on the real data and explain why that number is right. If `pytest -q` can't import `jobfeed`, fix that with config, not by editing tests. You are done when `pytest -q` is fully green.

**3. Backend: `search()` + `GET /jobs`**
> Add `search(jobs, city=None, role_contains=None, fresher_only=True)` to jobfeed/feed.py, reusing `fresher_feed`/`dedupe` rather than copying their logic.
> - City matching ignores case and knows aliases ("bangalore" == "Bengaluru").
> - `role_contains` is a case-insensitive substring of the title. Empty strings mean no filter.
> - Sort results newest first and never mutate the input list.
>
> Serve it as `GET /jobs?city=Pune&q=analyst`, returning a JSON list. Use the standard library only, with no new dependencies. Return 404 on unknown paths and 405 on non-GET requests. Start the server locally, curl it, and paste the real output as proof.

**4. Tests that prove it**
> Add a NEW test file and never edit the existing one. Cover:
> - experience edge cases, including None and empty strings
> - aliases with odd casing and spacing
> - URL canonicalisation
> - two different posts with the same title not being merged
> - dataset counts (325 raw -> 300 after dedupe)
> - search filters and ordering
> - the HTTP endpoint on a random free port
>
> Each assertion must check real behaviour, not repeat the implementation. Run the suite from the repo root and from another directory, and report the exact pass count.

**5. NOTES.md (honest, at most 10 lines)**
> Write NOTES.md in at most 10 lines: what broke, what you changed, the judgment calls, what you threw away, and what is still not fixed.
> Use numbers you actually measured, such as fresher-feed size before and after. Flag data problems you chose not to fix.
> Don't use marketing language or claim anything you haven't verified. If something could not be done, say so plainly.

**6. Ship**
> Commit the untouched starter code first and your changes second, so reviewers get a clean diff. Push to a new public GitHub repo.
> Confirm that tests/test_feed.py is byte-identical to the original and that no venv or cache files were committed.
> Deploy to Vercel, then curl the live `/jobs?city=Pune&q=analyst` URL and paste the response.
> If the deploy fails or needs a login you don't have, stop and report it instead of guessing or claiming success.
