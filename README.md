# Germany Job Market Analyser

Analysis of data and AI job postings in Germany: which cities and roles offer opportunities, and how common home office is.

## Goal
Help data science students and graduates see where the opportunities are in the German job market.
 Start the dashboard: streamlit run src/app.py
## Tech stack
Python, pandas, matplotlib, requests

## Results

Data source: public job search of the Bundesagentur für Arbeit (German Federal Employment Agency), collected with `src/collect.py`. Each chart is based on a sample of up to 200 postings per search term.

![Top cities](outputs/jobs_by_city.png)

![Home office share](outputs/homeoffice_by_role.png)

## How to run
1. Clone the repo
2. Create a virtual environment: python3 -m venv .venv
3. Activate it: source .venv/bin/activate
4. Install packages: pip install -r requirements.txt
5. Collect data: python src/collect.py
6. Run the analysis: python src/analyse.py
7. Start the dashboard: streamlit run src/app.py

## Project status
   Working prototype with real data and an interactive Streamlit dashboard. Next steps: skill extraction from job descriptions and deployment of the dashboard.

## Try skill extraction separately

Run `python src/skills.py --ba --title "Data Scientist" --ba-limit 10` for free
German skill counts. This searches the public Bundesagentur service used by
`src/collect.py` and reads up to ten current postings one second apart.
No account or personal key is required. Set `--ba-limit` from 1 to 50.
The output shows how many postings had readable descriptions. Counts cover only the
readable subset and do not change the dashboard or saved data.

Run `python src/skills.py --title "Data Scientist"` to try the daily US sample
from The [Jobs API](https://thejobsapi.com/) without a key. The sample can have
no matches. It is for testing the extractor, not measuring German hiring.

For a separate German search through The [Jobs API](https://thejobsapi.com), set `THEJOBSAPI_KEY` in your environment and add `--germany`.
This requires German coverage and uses account credits for one page of up to
100 matches. Each skill counts once per posting with a description, even if
mentioned several times. A mention does not imply a requirement. The script
prints only counts and leaves the BA data, database and charts untouched.

## Author
Harshith Yarramreddy, M.Sc. Web and Data Science, University of Koblenz
