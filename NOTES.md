# NOTES (track: Backend)
1. BROKE: `normalize_city` looked up aliases case-sensitively ("bangalore" worked, "Bangalore" didn't); `min_years` took the LAST number, so "0-2 yrs" read as 2; `dedupe` compared raw strings, so "DATA ANALYST"/"pune" duplicates survived.
2. FOUND, NOT FIXED: dedupe runs before the fresher filter, so the first copy of a duplicate wins and a "5+ years" post listed first hides a "Fresher" repost (12 posts, 164 vs 176). I tried filter-then-dedupe, then reverted: unsure the authors intended it and the spec says nothing on order. Pinned by an xfail test.
3. CHANGED: alias lookup lower-cased; `min_years` uses min of all numbers; dedupe key = lower-cased company + title + normalised city (so Delhi/New Delhi, Gurgaon/Gurugram merge).
4. ADDED: `search()` in jobfeed/feed.py (city alias/case-insensitive, title substring, newest first, input not mutated) and `GET /jobs?city=&q=&fresher_only=` in app.py (FastAPI). 25 tests pass + 1 xfail (item 2). Given tests/ is untouched; my tests live in extra_tests/. Added an empty conftest.py so bare `pytest -q` can import jobfeed (it failed on the original zip too).
5. JUDGEMENT CALLS: dedupe key ignores URL (spec says company+title+city), so utm params are irrelevant; "1-3 years" counts as fresher (min = 1, per the docstring).
6. NOT DONE: not deployed and no live URL yet; no pagination/auth/rate limiting; data is loaded once at startup.
7. DATA QUIRK, LEFT ALONE: 17 "Senior ..." titles are labelled Fresher/Internship (e.g. J002). I trust the experience field rather than guess; a title-based rule would be a product decision.
8. THREW AWAY: the filter-then-dedupe change (item 2); a dedupe draft with the URL in the key (contradicts the spec); stripping utm params from returned URLs (not asked for).
