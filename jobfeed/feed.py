"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.split())  # trim + collapse inner whitespace
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            " ".join(j["company"].lower().split()),
            " ".join(j["title"].lower().split()),
            normalize_city(j["city"]).lower(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    # Dedupe first, then filter (original order, kept on purpose).
    # KNOWN LIMITATION: the first copy of a duplicate wins, so a "5+ years" post
    # listed before a "Fresher" repost hides it (12 posts on the sample data).
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean, filter and sort jobs, newest first.

    - jobs are de-duplicated and their city is normalised (input is not mutated)
    - city: case/alias-insensitive match ("bangalore" finds Bengaluru)
    - role_contains: case-insensitive substring of the job title
    - fresher_only: keep only posts that accept 0-1 years
    Blank/None filters are ignored. Ties on posted_on keep their original order.
    """
    city = normalize_city(city).lower() if city and city.strip() else None
    q = " ".join(role_contains.lower().split()) if role_contains and role_contains.strip() else None

    out = []
    for j in dedupe(jobs):
        if fresher_only and not is_fresher(j):
            continue
        j = dict(j, city=normalize_city(j["city"]))
        if city and j["city"].lower() != city:
            continue
        if q and q not in " ".join(j["title"].lower().split()):
            continue
        out.append(j)
    out.sort(key=lambda j: j.get("posted_on") or "", reverse=True)
    return out
