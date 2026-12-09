from jobfeed.feed import load, search, fresher_feed, normalize_city, min_years

J = lambda **k: dict(dict(id="x", company="A", title="Data Analyst", city="Pune",
                          experience="Fresher", posted_on="2026-11-01", url="u"), **k)

def test_city_filter_is_case_and_alias_insensitive():
    jobs = [J(id="1", city="bangalore"), J(id="2", city="Pune")]
    assert [j["id"] for j in search(jobs, city="BENGALURU")] == ["1"]
    assert [j["id"] for j in search(jobs, city="Bangalore")] == ["1"]
    assert [j["id"] for j in search(jobs, city="pune")] == ["2"]

def test_role_filter_substring_case_insensitive():
    jobs = [J(id="1", title="DATA ANALYST"), J(id="2", title="Sales Executive")]
    assert [j["id"] for j in search(jobs, role_contains="analyst")] == ["1"]

def test_fresher_only_flag():
    jobs = [J(id="1"), J(id="2", company="B", experience="5+ years")]
    assert [j["id"] for j in search(jobs)] == ["1"]
    assert {j["id"] for j in search(jobs, fresher_only=False)} == {"1", "2"}

def test_sorted_newest_first_and_stable_on_ties():
    jobs = [J(id="a", company="a", posted_on="2026-11-01"), J(id="b", company="b", posted_on="2026-11-09"),
            J(id="c", company="c", posted_on="2026-11-01")]
    assert [j["id"] for j in search(jobs)] == ["b", "a", "c"]

def test_blank_filters_ignored_and_no_results_is_empty_list():
    jobs = [J()]
    assert len(search(jobs, city="", role_contains="  ")) == 1
    assert search(jobs, city="Nowhere") == []
    assert search([]) == []

def test_input_not_mutated():
    jobs = [J(city="bangalore")]
    search(jobs)
    assert jobs[0]["city"] == "bangalore"

def test_dedupe_across_city_aliases():
    jobs = [J(id="1", city="Delhi"), J(id="2", city="new delhi")]
    assert len(search(jobs)) == 1

def test_min_years_edges():
    assert min_years("0 to 1 year") == 0
    assert min_years("2+ years") == 2
    assert min_years("Freshers welcome") == 0
    assert min_years("experienced") is None

def test_real_data():
    jobs = load("data/jobs.json")
    feed = search(jobs)
    assert feed and feed == sorted(feed, key=lambda j: j["posted_on"], reverse=True)
    assert all(j["experience"] for j in feed)
    assert len({j["city"] for j in feed} & {"Bangalore", "bangalore", "PUNE", "Gurgaon", "Delhi"}) == 0
    assert search(jobs) == sorted(fresher_feed(jobs), key=lambda j: j["posted_on"], reverse=True)


import pytest

@pytest.mark.xfail(reason="known limitation: dedupe-first lets an earlier experienced post hide a fresher repost (see NOTES.md)", strict=True)
def test_fresher_post_not_hidden_by_experienced_duplicate():
    jobs = [J(id="old", experience="5+ years"), J(id="new", experience="Fresher")]
    assert [j["id"] for j in search(jobs)] == ["new"]
    assert [j["id"] for j in fresher_feed(jobs)] == ["new"]


def test_normalize_city_whitespace_and_aliases():
    assert normalize_city("  bangalore ") == "Bengaluru"
    assert normalize_city("Navi   Mumbai") == "Mumbai"
    assert normalize_city("GURGAON") == "Gurugram"
    assert normalize_city("new delhi") == "New Delhi"
    assert normalize_city("Remote") == "Remote"

def test_city_and_role_filters_combine():
    jobs = [J(id="1", company="a", city="Pune", title="Data Analyst"),
            J(id="2", company="b", city="Pune", title="Sales Executive"),
            J(id="3", company="c", city="Mumbai", title="Data Analyst")]
    assert [j["id"] for j in search(jobs, city="pune", role_contains="ANALYST")] == ["1"]

def test_internship_and_freshers_welcome_count_as_fresher():
    jobs = [J(id="1", company="a", experience="Internship"),
            J(id="2", company="b", experience="Freshers welcome"),
            J(id="3", company="c", experience="3-5 years")]
    assert {j["id"] for j in search(jobs)} == {"1", "2"}

def test_boundary_one_year_is_fresher_two_is_not():
    jobs = [J(id="1", company="a", experience="1-3 years"),
            J(id="2", company="b", experience="2+ years")]
    assert [j["id"] for j in search(jobs)] == ["1"]

def test_unparseable_experience_is_not_fresher():
    assert search([J(experience="experienced")]) == []

def test_dedupe_ignores_extra_whitespace_in_title():
    jobs = [J(id="1", title="Data  Analyst"), J(id="2", title="data analyst")]
    assert len(search(jobs)) == 1

def test_returned_city_is_normalised():
    assert search([J(city="PUNE")])[0]["city"] == "Pune"
    assert search([J(city="bangalore")])[0]["city"] == "Bengaluru"
