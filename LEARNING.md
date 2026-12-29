# Learning notes — Germany Job Market Analyser

## Run it

```bash
git clone https://github.com/harshithyarramreddy25-afk/Germany-job-market-analyser.git
cd Germany-job-market-analyser
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run src/app.py
```

(Check the README for the exact entry point if files move.)

## How it works

1. **Collect** — job postings are fetched from the Bundesagentur für Arbeit
   job-search API with `requests`, using search terms for data/AI roles.
2. **Clean** — `pandas` normalises fields such as city, employer and
   home-office flag, and drops duplicates.
3. **Store/query** — DuckDB/SQLite-style analytical queries aggregate
   postings by city, employer and remote share.
4. **Visualise** — Streamlit renders filters, KPI tiles and charts;
   `matplotlib`/`plotly` figures show distributions.
5. **Skills extraction** — `test_skills.py` checks the skill-matching
   logic that scans posting text for known skills.

## Concepts to learn deeply

- REST APIs: query parameters, pagination, rate limits, error handling.
- Data cleaning: missing values, inconsistent city names, deduplication.
- Aggregation with pandas `groupby` vs SQL `GROUP BY` — same idea.
- Streamlit state: every interaction reruns the script; cache expensive
  loads with `@st.cache_data`.
- Honest reporting: the dashboard shows the sample size (700+ postings)
  and source, so readers know what the numbers represent.

## Exercises

- Add a salary or contract-type filter and see which query changes.
- Compare “home-office share” by city and explain sampling bias.
- Write a test for a new skill keyword before adding it.
