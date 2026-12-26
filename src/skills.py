"""Count postings that mention each skill, including free BA job descriptions."""
import argparse
import json
import os
import time
from urllib.parse import quote
import re
from collections import Counter

import requests
from bs4 import BeautifulSoup

SKILLS = ("Python", "SQL", "Power BI", "Tableau", "Apache Spark", "TensorFlow", "PyTorch")


def count_skills(jobs, country):
    seen = set()
    counts = Counter()
    for job in jobs:
        text = (job.get("description_text") or "").strip()
        if job.get("country") != country or not text or job["id"] in seen:
            continue
        seen.add(job["id"])
        for skill in SKILLS:
            if re.search(rf"\b{re.escape(skill)}\b", text, re.IGNORECASE):
                counts[skill] += 1
    return len(seen), counts


def ba_description(ref):
    url = "https://www.arbeitsagentur.de/jobsuche/jobdetail/" + quote(ref, safe="")
    response = requests.get(url, timeout=30)
    if response.status_code in (404, 410):
        return ""
    response.raise_for_status()
    page = BeautifulSoup(response.content, "html.parser")
    for script in page.find_all("script", type="application/ld+json"):
        try:
            job = json.loads(script.get_text())
        except ValueError:
            continue
        if (isinstance(job, dict) and job.get("@type") == "JobPosting"
                and job.get("url") == url):
            return BeautifulSoup(job.get("description") or "", "html.parser").get_text(" ", strip=True)
    return ""


def ba_jobs(title, limit):
    response = requests.get(
        "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v6/jobs",
        headers={"X-API-Key": "jobboerse-jobsuche"},
        params={"was": title, "angebotsart": 1, "page": 1, "size": limit},
        timeout=30,
    )
    response.raise_for_status()
    seen = set()
    for row in response.json()["ergebnisliste"]:
        ref = (row.get("referenznummer") or "").strip()
        if not ref or ref in seen:
            continue
        time.sleep(1)
        seen.add(ref)
        yield {"id": ref, "country": "DE", "description_text": ba_description(ref)}
        if len(seen) >= limit:
            break


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--title", default="Data Scientist")
    sources = parser.add_mutually_exclusive_group()
    sources.add_argument("--ba", action="store_true", help="Read public Bundesagentur descriptions")
    parser.add_argument("--ba-limit", type=int, default=10, help="Maximum BA postings to check")
    sources.add_argument("--germany", action="store_true",
                        help="Use account credits for one German results page")
    args = parser.parse_args()
    if not args.title.strip():
        parser.error("Provide a job title")

    if args.ba:
        if not 1 <= args.ba_limit <= 50:
            parser.error("--ba-limit must be between 1 and 50")
        jobs = list(ba_jobs(args.title.strip(), args.ba_limit))
        total, counts = count_skills(jobs, "DE")
        print(f"Bundesagentur | {args.title} | {total}/{len(jobs)} postings with text")
        if not total:
            print("No readable descriptions found. Try another title or increase --ba-limit.")
    else:
        params = {"title": args.title, "limit": 100}
        headers = {}
        if args.germany:
            key = os.getenv("THEJOBSAPI_KEY")
            if not key:
                parser.error("--germany requires THEJOBSAPI_KEY with German coverage")
            headers["Authorization"] = f"Bearer {key}"
            params.update(country="DE", description="text")
            url = "https://api.thejobsapi.com/v1/jobs"
        else:
            url = "https://api.thejobsapi.com/v1/demo/jobs"

        response = requests.get(url, params=params, headers=headers, timeout=30)
        response.raise_for_status()
        page = response.json()
        country = "DE" if args.germany else "US"
        total, counts = count_skills(page["jobs"], country)
        source = "Germany" if args.germany else f"US demo ({page['sample']['size']} jobs)"
        print(f"{source} | {args.title} | first page: {total} unique postings with text")
    for skill, count in counts.most_common():
        print(f"{skill}: {count}")


if __name__ == "__main__":
    main()
