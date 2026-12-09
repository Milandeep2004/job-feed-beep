# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install pytest && pytest -q`. Three tests fail today. See `ISSUE.md`.

## Backend track
```
pip install -r requirements.txt -r requirements-dev.txt
pytest -q            # runs tests/ (given) and extra_tests/ (mine)
uvicorn app:app --reload      # GET /jobs?city=Pune&q=analyst
```
Deploy (e.g. Render): build `pip install -r requirements.txt`, start `uvicorn app:app --host 0.0.0.0 --port $PORT`.
