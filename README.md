# Luxury Goods: Asking Prices vs Retail for SouthPark Mall Brands on Rebag

DTSC 3602 (Fall 2026) group project.

**Research question:** How accurately can brand, item type, condition, and age predict the asking-price-to-estimated-retail-price ratio of luxury goods from SouthPark Mall brands listed on Rebag, compared with a brand-level median benchmark?

The target is based on Rebag's **advertised asking prices**, not completed sales, so it describes how items are listed, not what buyers paid.

## Data

We collected 25,000 listings on **October 20, 2026** from Rebag's public product feed ([shop.rebag.com/products.json](https://shop.rebag.com/products.json)). The site's `robots.txt` does not block this feed. The file is a snapshot of every listing for sale that day.

| File | Rows | What it is |
| --- | --- | --- |
| [`data/sample_200_rows.csv`](data/sample_200_rows.csv) | 200 | Preview of the cleaned training data that GitHub shows as a table |
| [`data/rebag_all_listings.csv`](https://raw.githubusercontent.com/ebut11/dtsc3602-luxury-resale/main/data/rebag_all_listings.csv) | 25,000 | Raw listings, all brands (6.8 MB; downloads instead of previewing) |
| [`data/clean/southpark_listings_clean.csv`](https://raw.githubusercontent.com/ebut11/dtsc3602-luxury-resale/main/data/clean/southpark_listings_clean.csv) | 15,863 | Cleaned SouthPark-brand listings, with a `split` column |
| [`data/clean/train.csv`](https://raw.githubusercontent.com/ebut11/dtsc3602-luxury-resale/main/data/clean/train.csv) | 12,557 | Rows for analysis and model development (1,839 with a target) |
| `data/clean/test.csv` | 3,306 | **Final test set. Do not open or use until D6** (464 with a target) |
| [`data/clean/cleaning_log.csv`](data/clean/cleaning_log.csv) | 5 | Rows removed or changed at each cleaning step |

- **[Data dictionary](docs/data_dictionary.md):** every column, its type, values and source, plus the cleaning rules.
- **[Audit report](reports/audit_report.md):** completeness and representativeness checks.

### Final test set

The test set is 20% of bag models, chosen at random (seed 3602) so that no model appears in both `train.csv` and `test.csv`. All exploration, plots and model choices use `train.csv` only. The test set is used once, in D6, to evaluate the frozen model and the brand-median benchmark.

### Known limitations

- Prices are advertised asking prices, not completed sales. Older listings may include markdowns.
- Only 14.5% of rows have an estimated retail price, and all of them are partner (dropship) listings.
- `estimated_retail_price` is Rebag's estimate and likely reflects today's retail price; the ratio never exceeds 83.3%.
- Production year is only available for Louis Vuitton and Chanel.
- Data is used for coursework only. Rebag is the source of all listing data.

## Running the project

Uses [uv](https://docs.astral.sh/uv/). Install the dependencies with `uv sync`, then:

```
uv run python scripts/clean_data.py data/rebag_all_listings.csv data/clean
uv run python scripts/audit_checks.py data/clean reports/audit_report.md
uv run python scripts/build_excel.py data/clean docs/data_dictionary.md rebag_southpark_brands.xlsx
```

`build_excel.py` makes a readable Excel workbook (training rows only) with summary, age, data dictionary and cleaning-log tabs.

### EDA figures (D2)

```
uv run python scripts/eda_plots.py data/clean/train.csv reports/figures
```

Writes the five figures in [`reports/figures/`](reports/figures). They use training rows only.

### Dashboard (Supabase + Streamlit + Modal)

**Live dashboard:** https://ebut11--dtsc3602-luxury-dashboard-dashboard.us-east.modal.run

The dashboard reads the cleaned **training** rows from a Supabase table. The test set never goes to Supabase.

1. In a Supabase project, open the SQL Editor and run [`supabase/schema.sql`](supabase/schema.sql). It creates `listings_train` with row level security and read-only public access.
2. Copy `.env.example` to `.env` and fill in your project URL and keys. `.env` is git-ignored, so never commit it.
3. Load the rows: `uv run python scripts/load_supabase.py data/clean/train.csv`
4. Run it locally: `uv run streamlit run app/dashboard.py`
5. Deploy on Modal. This uses only the read-only publishable key:
   ```
   uv run modal secret create supabase-dtsc3602 SUPABASE_URL=... SUPABASE_KEY=...
   uv run modal deploy modal_app.py
   ```

To test without Supabase, set `LOCAL_CSV=data/clean/train.csv` before step 4. The page then says the data source is a local CSV.

To collect a fresh copy of the raw data (results will differ, since Rebag's inventory changes daily):

```
uv run python scripts/crawl_shopify.py https://shop.rebag.com raw/rebag
uv run python scripts/parse_rebag.py raw/rebag data
```

`crawl_shopify.py` downloads the feed 250 listings per page, waiting 1.5 seconds between requests. Shopify stops at page 100, so the crawl returns up to 25,000 listings. `parse_rebag.py` turns the raw pages into the CSV.

## Fitted pipeline and API (D4)

The D3 model (ridge regression) is saved as a fitted scikit-learn Pipeline and served with FastAPI on Modal. Code, artifact, tests and rebuild steps are in [`d4/`](d4/README.md).

- API: https://ebut11--luxury-resale-d4-web.us-east.modal.run
- Docs: https://ebut11--luxury-resale-d4-web.us-east.modal.run/docs

## Website and API tests (D5)

All deliverables are indexed in [`DELIVERABLES.md`](DELIVERABLES.md). The D3 model evaluation notebook is in [`d3/`](d3/), with its outputs in [`reports/d3/`](reports/d3/). Final test-set results (D6) are in [`d6/`](d6/): the frozen model's MAE is 10.83 vs. 11.88 for the brand-median benchmark on 464 held-out listings. The consumer site shown in the demo video is in [`d5/consumer_site/`](d5/consumer_site/README.md).

**Live website:** https://dtsc3602-luxury-resale1.vercel.app/

The website's files are at the repository root: `index.html`, `app.js`, `styles.css`, `brand-medians.json` and `vercel.json`. Vercel serves them as a static site. The older `frontend/` folder is the earlier checker from D2 and doesn't call the API.

How the site works:
- **Inputs:** brand, item type, condition, age band (or Unknown) and estimated retail price.
- **Prediction:** it sends them to the live Modal API (`POST /predict`) and shows the estimated asking price, the % of retail and any warnings.
- **Comparison:** it shows the brand's training median for comparison, from `brand-medians.json`.
- **Waiting and errors:** a loading message is shown, and the form is disabled while it waits. Separate messages explain invalid input (422), the service being unavailable, timeouts and network errors, and the form can be resubmitted.

### API tests (Postman)

[`d5/D5_Luxury_Resale.postman_collection.json`](d5/D5_Luxury_Resale.postman_collection.json) has 7 requests and 24 assertions. Its `baseUrl` variable points to the deployed API.

| Request | Checks |
|---|---|
| `GET /health` | HTTP 200; model is loaded |
| `GET /pipeline/info` | HTTP 200; artifact scikit-learn version matches the server; steps are prepare → encode → model; lists the five inputs and the training size |
| `POST /predict` (Gucci, unknown age) | HTTP 200; percentage within the 0–83.3% cap; dollar amount agrees with the percentage; warning and cap fields present; matches the D4 reference result |
| `POST /predict` (Louis Vuitton, 6–10 years) | HTTP 200; percentage within the cap; dollar amount agrees; warning and cap fields present |
| `POST /predict` (Breitling watch) | HTTP 200; percentage within the cap; dollar amount agrees; warning and cap fields present; warns about sparse brand and item-type data |
| `POST /predict` with retail price 0 | HTTP 422; error names `estimated_retail_price` |
| `POST /predict` with no condition | HTTP 422; error names `condition` |

To run the tests:
- **In Postman:** import the collection and run it with the Collection Runner.
- **From the command line:** `npx newman run d5/D5_Luxury_Resale.postman_collection.json`

The latest run against the deployed API (Nov 24) passed all 24 assertions, with 0 failures. The evidence:
- **Output:** [`d5/newman_results.txt`](d5/newman_results.txt), with a screenshot in [`d5/Newman_24_of_24_passed.png`](d5/Newman_24_of_24_passed.png) and the full JSON report in [`d5/newman_results.json`](d5/newman_results.json).
- **Earlier Postman run:** [`d5/Postman_runner_2026-11-23.jpg`](d5/Postman_runner_2026-11-23.jpg) shows the team's Postman Collection Runner on Nov 23, before the pipeline-info request was added (20/20 passed).

## AI disclosure

The data collection, cleaning and audit scripts were written with Claude Code (Anthropic), within the course AI policy.
