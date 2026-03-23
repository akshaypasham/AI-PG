# LinkedIn Job Scraper — DevOps / SRE / MLOps

## Objective
Scrape LinkedIn for DevOps/SRE/MLOps/Platform/Cloud Engineering roles posted in
the **last 24 hours**, flag C2C (Corp-to-Corp) opportunities, score each job
against the candidate's resume skills, and export a ranked Excel file.

## Candidate Profile
- **Name:** Sai Akshay Pasham
- **Title:** Lead DevOps & AI/MLOps Engineer
- **Location:** Wharton, NJ
- **Resume:** `output/resume_sai_akshay_pasham.pdf` / `tools/build_resume.py`

## Inputs Required
- No API keys required — uses LinkedIn's public guest API directly.
- `FIRECRAWL_API_KEY` is present in `.env` but NOT used for this tool.
  (Note: Firecrawl explicitly blocks LinkedIn. This tool uses `requests` + `beautifulsoup4` against LinkedIn's internal guest API endpoints instead.)

## Tool
```bash
.venv/bin/python tools/scrape_linkedin_jobs.py
```

## Output
| File | Description |
|---|---|
| `output/linkedin_jobs_YYYYMMDD_HHMMSS.xlsx` | Main deliverable — color-coded Excel |
| `.tmp/linkedin_jobs_final.json` | Full backup with all fields |
| `.tmp/linkedin_raw.json` | Raw search-page results (written mid-run for safety) |

## Search Configuration
| Parameter | Value |
|---|---|
| Job titles | DevOps Engineer, Lead DevOps Engineer, Platform Engineer, SRE, MLOps Engineer, Cloud Engineer, Infrastructure Engineer |
| Time filter | Last 24 hours (`f_TPR=r86400`) |
| Locations | Remote US + Wharton NJ 50-mile radius |
| Sort | Date descending |

## Excel Schema
| Column | Description |
|---|---|
| Job Title | Role name as listed |
| Company | Hiring company |
| Location | City / Remote |
| Posted | Time since posting (e.g. "3 hours ago") |
| C2C | Yes / No |
| C2C Keywords | Which keywords triggered the flag |
| Match Score (%) | % of resume skills found in description |
| Matched Skills | List of matched skill keywords |
| Employment Type | Full-time / Contract / etc. |
| Salary | Extracted salary range if listed |
| Job URL | Direct link to LinkedIn posting |
| Description Snippet | First 500 chars of job description |
| Search Query | Which search term surfaced this job |
| Search Location | Remote US or Wharton NJ |

## Row Color Coding
- **Green** → C2C = Yes (prioritize these)
- **Yellow** → Match score ≥ 50% (strong fit, non-C2C)
- **White** → All other results

## C2C Detection Keywords
`c2c`, `corp to corp`, `corp-to-corp`, `corp2corp`, `1099`,
`w2/c2c`, `w2 or c2c`, `independent contractor`, `contract only`

## Resume Skills Used for Scoring
AWS, GCP, Azure, EKS, GKE, EC2, S3, IAM, Kubernetes, Docker, ArgoCD,
Kustomize, Helm, Spinnaker, OpenShift, GitOps, Terraform, Ansible, Chef,
Jenkins, GitHub Actions, Azure DevOps, Prometheus, Grafana, ELK, PagerDuty,
Python, Bash, MLOps, Claude, SRE, SLO, DORA, WizScan, JFrog, PCI-DSS

## How It Works
1. Builds LinkedIn search URLs for each query × location combination (14 total)
2. Scrapes each search results page via Firecrawl (`proxy=stealth`, `wait_for=4000ms`)
3. Parses job IDs + metadata (title, company, location, posted) from markdown + links
4. Deduplicates across all searches by job ID
5. Scrapes each individual job page for the full description
6. Detects C2C keywords in full description
7. Scores description against 40 resume skills → percentage match
8. Extracts salary and employment type via regex
9. Sorts: C2C first, then by match score descending
10. Exports color-coded Excel + JSON backup

## Known Constraints & Workarounds

### LinkedIn Guest API
This tool hits LinkedIn's internal guest API endpoints — the same ones their
own frontend uses for unauthenticated browsing. No login or API key needed.

- Search API: `linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search`
- Detail API: `linkedin.com/jobs-guest/jobs/api/jobPosting/{job_id}`

LinkedIn may still rate-limit or block these endpoints. If you get 0 results:
1. Increase `REQUEST_DELAY` to 3–5 seconds
2. Run during off-peak hours
3. Check if the HTML structure changed — look at `.tmp/linkedin_raw.json`
   and update the BeautifulSoup selectors in `parse_search_page()` if needed

### Description Truncation
LinkedIn truncates descriptions on public (unauthenticated) pages. The skill
match score and C2C detection operate on whatever Firecrawl returns. A low
match score doesn't necessarily mean a bad fit — check the URL directly.

### "0 jobs found" after run
- LinkedIn changed their HTML structure — update the regex patterns in
  `parse_jobs_from_markdown()` in `tools/scrape_linkedin_jobs.py`
- Look at `.tmp/linkedin_raw.json` to see raw markdown returned by Firecrawl

### Rate Limits
No API credits consumed — direct HTTP requests to LinkedIn guest APIs.
If you see HTTP 429 responses in the output, increase `REQUEST_DELAY`.

## Updating Search Queries
Edit `SEARCH_QUERIES` list in `tools/scrape_linkedin_jobs.py`.
No other changes needed.

## Updating Resume Skills
Edit `RESUME_SKILLS` list in `tools/scrape_linkedin_jobs.py` to match
any resume updates made in `tools/build_resume.py`.
