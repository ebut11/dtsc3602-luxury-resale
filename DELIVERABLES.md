# Group 12 – All deliverables (DTSC 3602, Fall 2026)

Evan Butler, Dmytro Sichkar, Jaia McGee, Nayely Cruz, Aidan Bearman

**Research question:** How accurately can brand, item type, condition, and age predict the asking-price-to-estimated-retail-price ratio of luxury goods from SouthPark Mall brands listed on Rebag, compared with a brand-level median benchmark?

The target is the *asking* price on Rebag divided by Rebag's estimated retail price. These are asking prices, not sale prices.

| Deliverable | Where |
|---|---|
| **D2** Data prep & EDA | `scripts/`, `supabase/`, `app/dashboard.py`, `reports/figures/`, `reports/audit_report.md`, `docs/data_dictionary.md` |
| **D3** Model evaluation | Notebook: `d3/d3_model_evaluation.ipynb` (runs from the repo root and uses only `data/clean/train.csv`) · Outputs: `reports/d3/` |
| **D4** Fitted pipeline + API | `d4/` (pipeline, FastAPI, Modal app, tests) |
| **D5** Working app + tests | Submitted site: repo root (`index.html`, `app.js`, `styles.css`, `vercel.json`) and `frontend/` · Postman + screenshots: `d5/` · Consumer site shown in the demo video: `d5/consumer_site/` |
| **D6** Final test results | `d6/evaluate_test.py` (scores the frozen D4 model on `data/clean/test.csv`) · Results: `d6/test_results.csv`, `d6/test_predictions.csv` |

## Key results (D3)
Grouped 5-fold cross-validation by bag model, 1,839 training rows:

| Model | MAE (pct. points) |
|---|---|
| Brand median (baseline) | 12.37 |
| Ridge, core four features | 12.01 |
| **Ridge, core four + log retail price (selected)** | **10.54** |

## Final test results (D6)
The frozen D4 model (no refitting) scored on the reserved test split: 464 listings with a target, from bag models never seen in training. MAE in percentage points; error is prediction minus actual.

| Rows | n | Ridge model MAE | Brand-median MAE | Model mean error |
|---|---|---|---|---|
| All test rows | 464 | **10.83** | 11.88 | +0.58 |
| Handbags | 428 | 10.82 | 12.04 | +0.61 |
| Other item types | 36 | 10.95 | 9.98 | +0.18 |

The model beats the brand-median benchmark by about 1 point overall and holds close to its cross-validated MAE (10.54). The gain comes from handbags; on the 36 non-handbag listings the brand median does slightly better, though that group is small. Reproduce with `uv run python -m d6.evaluate_test`.

## Live links
- D5 website (submitted): https://dtsc3602-luxury-resale1.vercel.app/
- D5 consumer site (demo video): https://resale-lab-d5.vercel.app
- Model API (submitted D4): https://ebut11--luxury-resale-d4-web.us-east.modal.run/docs

Both deployed APIs run the same D4 code. The consumer site calls a copy deployed on Jaia's Modal account (https://jaiamcgee--luxury-resale-d4-web.us-east.modal.run). To point it at a different API, set `MODAL_API_URL` in its Vercel project.
