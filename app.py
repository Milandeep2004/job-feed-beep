"""GET /jobs?city=Pune&q=analyst -> fresher jobs as JSON, newest first."""
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Query

from jobfeed.feed import load, search

DATA = Path(__file__).parent / "data" / "jobs.json"
JOBS = load(DATA)  # loaded once at startup; the file is static

app = FastAPI(title="Fresher job feed")


@app.get("/jobs")
def jobs(
    city: Optional[str] = None,
    q: Optional[str] = None,
    fresher_only: bool = Query(True, description="set false to include experienced roles"),
):
    results = search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
    return {"count": len(results), "jobs": results}


@app.get("/healthz")
def healthz():
    return {"ok": True}
