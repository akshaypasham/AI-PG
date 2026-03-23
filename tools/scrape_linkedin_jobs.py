"""
scrape_linkedin_jobs.py
Scrapes LinkedIn for DevOps/SRE/MLOps/Platform/Cloud roles posted in the last
24 hours using LinkedIn's public guest API (no login, no Firecrawl needed).
Flags C2C (Corp-to-Corp) opportunities, scores each job against the candidate's
resume skills, and exports a ranked, color-coded Excel file.

Usage:
    /Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12 tools/scrape_linkedin_jobs.py

Output:
    output/linkedin_jobs_YYYYMMDD_HHMMSS.xlsx
    .tmp/linkedin_jobs_final.json   (full backup)
    .tmp/linkedin_raw.json          (intermediate, written mid-run)

Workflow:
    workflows/linkedin_job_scraper.md
"""

import re
import sys
import time
import json
from pathlib import Path
from datetime import datetime
from urllib.parse import quote_plus

sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
from bs4 import BeautifulSoup
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter

from tools.utils import tmp_path

# ── HTTP session ───────────────────────────────────────────────────────────────
SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent":      "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/124.0.0.0 Safari/537.36",
    "Accept":          "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate, br",
})

# ── Resume skills for match scoring ───────────────────────────────────────────
# Sourced from candidate: Sai Akshay Pasham — Lead DevOps & AI/MLOps Engineer
RESUME_SKILLS = [
    # Cloud
    "aws", "gcp", "azure", "eks", "gke", "ec2", "s3", "iam", "vpc",
    "cloudformation", "cloudwatch", "cloudtrail", "security hub",
    # Containers & orchestration
    "kubernetes", "k8s", "docker", "openshift", "ocp",
    # GitOps & CD
    "argocd", "kustomize", "helm", "spinnaker", "gitops",
    # CI/CD
    "jenkins", "github actions", "azure pipelines", "azure devops",
    "jfrog", "artifactory",
    # IaC
    "terraform", "ansible", "chef",
    # Security
    "wizscan", "pci-dss", "pci", "tls", "ssl", "pki", "key vault",
    # Observability
    "prometheus", "grafana", "elk", "pagerduty",
    # Languages
    "python", "bash",
    # MLOps / AI
    "mlops", "claude", "llm", "anthropic",
    # SRE concepts
    "sre", "slo", "sla", "mttr", "dora",
]

# ── C2C detection keywords ─────────────────────────────────────────────────────
C2C_KEYWORDS = [
    "c2c",
    "corp to corp",
    "corp-to-corp",
    "corp2corp",
    "1099",
    "w2/c2c",
    "w2 or c2c",
    "w2/1099",
    "independent contractor",
    "contract only",
    "contract position",
]

# ── Search configuration ───────────────────────────────────────────────────────
SEARCH_QUERIES = [
    "DevOps Engineer",
    "Lead DevOps Engineer",
    "Platform Engineer",
    "Site Reliability Engineer",
    "MLOps Engineer",
    "Cloud Engineer",
    "Infrastructure Engineer",
]

# LinkedIn geoIds: United States = 103644278 | New Jersey = 21155
LOCATIONS = [
    {
        "name":   "Remote US",
        "geo_id": "103644278",
        "loc":    "United States",
        "remote": True,
    },
    {
        "name":   "New Jersey / NY Metro",
        "geo_id": "21155",
        "loc":    "New Jersey, United States",
        "remote": False,
    },
]

PAGES_PER_QUERY = 3       # 10 results/page → up to 30 per query
REQUEST_DELAY   = 1.5     # seconds between calls


# ── LinkedIn guest API helpers ─────────────────────────────────────────────────
SEARCH_API = (
    "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
    "?keywords={keywords}&location={location}&geoId={geo_id}"
    "&start={start}&f_TPR=r86400&sortBy=DD{remote_param}"
)
DETAIL_API = "https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{job_id}"


def build_search_url(query: str, loc: dict, start: int) -> str:
    remote_param = "&f_WT=2" if loc.get("remote") else ""
    return SEARCH_API.format(
        keywords    = quote_plus(query),
        location    = quote_plus(loc["loc"]),
        geo_id      = loc["geo_id"],
        start       = start,
        remote_param= remote_param,
    )


def fetch(url: str, retries: int = 2) -> str | None:
    """GET with simple retry on 429/5xx."""
    for attempt in range(retries + 1):
        try:
            r = SESSION.get(url, timeout=20)
            if r.status_code == 200:
                return r.text
            if r.status_code == 429:
                wait = 10 * (attempt + 1)
                print(f"    Rate-limited — waiting {wait}s …")
                time.sleep(wait)
            else:
                print(f"    HTTP {r.status_code} for {url}")
                return None
        except Exception as e:
            print(f"    Request error: {e}")
    return None


# ── Parsing ────────────────────────────────────────────────────────────────────
def parse_search_page(html: str) -> list[dict]:
    """Parse a LinkedIn search-results page into a list of partial job dicts."""
    soup = BeautifulSoup(html, "html.parser")
    cards = soup.find_all("div", class_="job-search-card")
    jobs  = []
    for card in cards:
        urn = card.get("data-entity-urn", "")
        m   = re.search(r"jobPosting:(\d+)", urn)
        if not m:
            continue
        job_id = m.group(1)

        title    = card.find("h3", class_="base-search-card__title")
        company  = card.find("h4", class_="base-search-card__subtitle")
        location = card.find("span", class_="job-search-card__location")
        time_tag = card.find("time")
        link_tag = card.find("a", class_="base-card__full-link")

        jobs.append({
            "job_id":          job_id,
            "title":           title.get_text(strip=True)    if title    else "",
            "company":         company.get_text(strip=True)  if company  else "",
            "location":        location.get_text(strip=True) if location else "",
            "posted":          time_tag.get("datetime", "")  if time_tag else "",
            "url":             f"https://www.linkedin.com/jobs/view/{job_id}/",
            "description":     "",
            "employment_type": "",
            "salary":          "",
            "c2c":             False,
            "c2c_keywords":    [],
            "match_score":     0.0,
            "matched_skills":  [],
            "search_query":    "",
            "search_location": "",
        })
    return jobs


def parse_job_detail(html: str) -> dict:
    """Parse a LinkedIn job-detail page into description + criteria fields."""
    soup = BeautifulSoup(html, "html.parser")

    desc_tag = soup.find("div", class_="description__text")
    description = desc_tag.get_text(separator=" ", strip=True) if desc_tag else ""

    employment_type = ""
    for item in soup.find_all("li", class_="description__job-criteria-item"):
        label = item.find("h3")
        value = item.find("span")
        if label and value and "employment" in label.get_text(strip=True).lower():
            employment_type = value.get_text(strip=True)
            break

    return {"description": description, "employment_type": employment_type}


# ── Analysis ───────────────────────────────────────────────────────────────────
def detect_c2c(text: str) -> tuple[bool, list]:
    low   = text.lower()
    found = [kw for kw in C2C_KEYWORDS if kw in low]
    return bool(found), found


def score_skills(text: str) -> tuple[float, list]:
    low     = text.lower()
    matched = [s for s in RESUME_SKILLS if s in low]
    pct     = round(len(matched) / len(RESUME_SKILLS) * 100, 1)
    return pct, matched


def extract_salary(text: str) -> str:
    m = re.search(
        r"\$[\d,]+(?:\s*[-–]\s*\$[\d,]+)?(?:\s*/\s*(?:yr|year|hr|hour|mo|month|annum))?",
        text, re.IGNORECASE,
    )
    return m.group(0) if m else ""


# ── Excel export ───────────────────────────────────────────────────────────────
HEADERS = [
    "Job Title", "Company", "Location", "Posted",
    "C2C", "C2C Keywords", "Match Score (%)", "Matched Skills",
    "Employment Type", "Salary", "Job URL", "Description Snippet",
    "Search Query", "Search Location",
]
COL_WIDTHS = [32, 26, 22, 13, 7, 28, 14, 45, 16, 16, 52, 65, 28, 18]


def export_to_excel(jobs: list, path: Path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "LinkedIn Jobs"

    # Header
    h_fill = PatternFill("solid", fgColor="0A193C")
    h_font = Font(bold=True, color="FFFFFF", size=10)
    for col, label in enumerate(HEADERS, 1):
        c = ws.cell(row=1, column=col, value=label)
        c.fill = h_fill
        c.font = h_font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 28
    ws.freeze_panes = "A2"

    green_fill  = PatternFill("solid", fgColor="C8F0C8")
    yellow_fill = PatternFill("solid", fgColor="FFF5B0")

    for r, job in enumerate(jobs, 2):
        c2c_yes     = job.get("c2c", False)
        match_score = job.get("match_score", 0)
        row_fill    = green_fill if c2c_yes else (yellow_fill if match_score >= 50 else None)

        desc    = job.get("description", "")
        snippet = (desc[:500] + "…") if len(desc) > 500 else desc

        values = [
            job.get("title", ""),
            job.get("company", ""),
            job.get("location", ""),
            job.get("posted", ""),
            "Yes" if c2c_yes else "No",
            ", ".join(job.get("c2c_keywords", [])),
            match_score,
            ", ".join(job.get("matched_skills", [])),
            job.get("employment_type", ""),
            job.get("salary", ""),
            job.get("url", ""),
            snippet,
            job.get("search_query", ""),
            job.get("search_location", ""),
        ]
        wrap_cols = {6, 8, 12}
        for col, val in enumerate(values, 1):
            cell = ws.cell(row=r, column=col, value=val)
            cell.alignment = Alignment(vertical="top", wrap_text=(col in wrap_cols))
            if row_fill:
                cell.fill = row_fill

    for col, w in enumerate(COL_WIDTHS, 1):
        ws.column_dimensions[get_column_letter(col)].width = w

    wb.save(path)


# ── Main ───────────────────────────────────────────────────────────────────────
def main():
    all_jobs: dict[str, dict] = {}   # keyed by job_id — deduplicates across searches

    print(f"\n{'='*62}")
    print("  LinkedIn Job Scraper — DevOps / SRE / MLOps  (last 24 hrs)")
    print(f"{'='*62}\n")

    # ── Step 1: Search result pages ───────────────────────────────────────────
    total = len(SEARCH_QUERIES) * len(LOCATIONS)
    n = 0
    for loc in LOCATIONS:
        for query in SEARCH_QUERIES:
            n += 1
            print(f"[{n}/{total}] {query!r} | {loc['name']}")
            page_new = 0

            for page in range(PAGES_PER_QUERY):
                start = page * 10
                url   = build_search_url(query, loc, start)
                html  = fetch(url)
                if not html:
                    break

                jobs = parse_search_page(html)
                if not jobs:
                    break   # no more results

                for job in jobs:
                    job["search_query"]    = query
                    job["search_location"] = loc["name"]
                    if job["job_id"] not in all_jobs:
                        all_jobs[job["job_id"]] = job
                        page_new += 1

                time.sleep(REQUEST_DELAY)

            print(f"  → {page_new} new unique jobs")

    print(f"\n── Unique jobs after dedup: {len(all_jobs)} ──\n")

    # Save intermediate results
    raw_path = tmp_path("linkedin_raw.json")
    with open(raw_path, "w") as f:
        json.dump(list(all_jobs.values()), f, indent=2)

    # ── Step 2: Fetch job detail pages ────────────────────────────────────────
    jobs_list = list(all_jobs.values())
    for i, job in enumerate(jobs_list):
        title   = job.get("title") or "Unknown"
        company = job.get("company") or "?"
        print(f"[{i+1}/{len(jobs_list)}] {title} @ {company}")

        url  = DETAIL_API.format(job_id=job["job_id"])
        html = fetch(url)

        if html:
            detail = parse_job_detail(html)
            job["description"]     = detail["description"]
            job["employment_type"] = detail["employment_type"] or job.get("employment_type", "")

            job["c2c"],          job["c2c_keywords"]    = detect_c2c(job["description"])
            job["match_score"],  job["matched_skills"]  = score_skills(job["description"])
            job["salary"]                               = extract_salary(job["description"])

            tags = []
            if job["c2c"]:
                tags.append("C2C")
            tags.append(f"match {job['match_score']}%")
            print(f"  → {' | '.join(tags)}")
        else:
            job.setdefault("c2c", False)
            job.setdefault("c2c_keywords", [])
            job.setdefault("match_score", 0.0)
            job.setdefault("matched_skills", [])
            job.setdefault("salary", "")

        time.sleep(REQUEST_DELAY)

    # ── Step 3: Sort — C2C first, then by match score ─────────────────────────
    jobs_list.sort(key=lambda j: (not j.get("c2c", False), -j.get("match_score", 0)))

    c2c_count = sum(1 for j in jobs_list if j.get("c2c"))
    print(f"\n── C2C roles: {c2c_count} / {len(jobs_list)} total ──")

    # ── Step 4: Export ────────────────────────────────────────────────────────
    out_dir   = Path(__file__).parent.parent / "output"
    out_dir.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path  = out_dir / f"linkedin_jobs_{timestamp}.xlsx"

    export_to_excel(jobs_list, out_path)
    print(f"\n✓ Excel saved:  {out_path}")

    final_json = tmp_path("linkedin_jobs_final.json")
    with open(final_json, "w") as f:
        json.dump(jobs_list, f, indent=2)
    print(f"✓ JSON backup:  {final_json}")
    print(f"\nDone — {len(jobs_list)} jobs exported ({c2c_count} C2C flagged).\n")


if __name__ == "__main__":
    main()
