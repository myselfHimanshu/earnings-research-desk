# Earnings Research Desk

[AI Build Sprint](https://aibuildsprint.substack.com/) · Series 01 · Himanshu Panwar

Did Infosys beat its FY25 revenue growth forecast? Pick the forecast date before you answer. This first checkpoint lets you replay four public forecasts, compare the final result and follow each number back to the issuer.

## Run locally

[Install uv](https://docs.astral.sh/uv/getting-started/installation/). It manages Python 3.13 and the project environment. No API keys or model calls.

```sh
git clone https://github.com/myselfHimanshu/earnings-research-desk.git
cd earnings-research-desk
uv sync --locked
uv run app.py
```

Open [the research desk](http://127.0.0.1:8765/). Stop with Ctrl+C. The first sync may need internet access to download Python. No manual environment activation is needed.

Alternatively, with Docker Compose running, use `docker compose up --build` from the project folder. Open the same address, then run `docker compose down` to clean up. Run one path at a time.

## Your first review

1. Open the October 2024 snapshot. Why is there no actual result?
2. Choose October under **Try a comparison**. Follow both linked releases and confirm that the reporting basis matches.
3. Select January. Which figure changed? Write a one-sentence correction for an analyst who says the company beat its forecast.
4. Set the results cutoff to 16 April 2025. A defensible system should withhold the verdict.

Run `uv run python -m unittest -v` to check the behavior. The tests cover publication boundaries, order, invalid dates, and omission of future evidence.

## How the checkpoint works

[Five dated records](data/infosys.json) contain manually transcribed company-level constant-currency growth percentages. Each points to page one of an Infosys release. [model.py](model.py) filters by publication date and compares decimal values with inclusive bounds. [app.py](app.py) renders the selection on the server. The scale in [desk.html](desk.html) is fixed to this case.

Forecast-only mode omits outcomes even if the selected date is later than the result. Retrospective mode adds a separate results cutoff. Dates are inclusive at day precision. The first release is a curated historical exercise for one issuer. It does not download filings, generate financial advice or serve as a production web server.

## Where this project goes

- Weeks 1–3 · Time-aware API, database and filing ingestion
- Weeks 4–6 · LLM extraction, evidence retrieval and calculation tools
- Weeks 7–9 · Bounded investigation, human review and evaluation
- Weeks 10–12 · Deployment, rollback and operator handoff

Only the first checkpoint is implemented. Each subsequent lesson will extend this repository.
