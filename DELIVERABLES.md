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

## Key results (D3)
Grouped 5-fold cross-validation by bag model, 1,839 training rows:

| Model | MAE (pct. points) |
|---|---|
| Brand median (baseline) | 12.37 |
| Ridge, core four features | 12.01 |
| **Ridge, core four + log retail price (selected)** | **10.54** |

The test split (`data/clean/test.csv`) is reserved for D6.

## Live links
- D5 website (submitted): https://dtsc3602-luxury-resale1.vercel.app/
- D5 consumer site (demo video): https://resale-lab-d5.vercel.app
- Model API (submitted D4): https://ebut11--luxury-resale-d4-web.us-east.modal.run/docs

Both deployed APIs run the same D4 code. The consumer site calls a copy deployed on Jaia's Modal account (https://jaiamcgee--luxury-resale-d4-web.us-east.modal.run). To point it at a different API, set `MODAL_API_URL` in its Vercel project.
