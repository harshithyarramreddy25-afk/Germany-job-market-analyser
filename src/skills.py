"""Count postings that mention each skill, separately from the BA snapshot."""
import argparse
import os
import re
from collections import Counter

import requests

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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--title", default="Data Scientist")
    parser.add_argument("--germany", action="store_true",
                        help="Use account credits for one German results page")
    args = parser.parse_args()
    if not args.title.strip():
        parser.error("Provide a job title")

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
