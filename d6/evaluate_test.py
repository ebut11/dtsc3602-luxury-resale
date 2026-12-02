"""Final test-set evaluation (D6) of the frozen D4 model.

Run from the repository root:  uv run python -m d6.evaluate_test
Loads d4/resale_pipeline.joblib as submitted (no refitting) and scores it on the
reserved data/clean/test.csv rows that have a target. The benchmark is each
brand's median asking_price_ratio in train.csv (overall train median for a brand
with no training rows). Predictions are capped the same way the API caps them.
Writes d6/test_results.csv (overall and by item type) and d6/test_predictions.csv.
"""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from d4.train import INPUTS, TARGET

ROOT = Path(__file__).resolve().parents[1]
MODEL_FILE = ROOT / "d4" / "resale_pipeline.joblib"
TRAIN_FILE = ROOT / "data" / "clean" / "train.csv"
TEST_FILE = ROOT / "data" / "clean" / "test.csv"
OUT_DIR = ROOT / "d6"


def summarize(name, rows):
    return {
        "group": name,
        "rows": len(rows),
        "model_mae": round(float(rows["model_error"].abs().mean()), 2),
        "brand_median_mae": round(float(rows["baseline_error"].abs().mean()), 2),
        "model_mean_error": round(float(rows["model_error"].mean()), 2),
    }


def main():
    bundle = joblib.load(MODEL_FILE)
    pipeline, metadata = bundle["pipeline"], bundle["metadata"]
    low, high = metadata["prediction_cap"]

    train = pd.read_csv(TRAIN_FILE, encoding="utf-8-sig")
    train = train.loc[train[TARGET].notna()]
    test = pd.read_csv(TEST_FILE, encoding="utf-8-sig")
    test = test.loc[test[TARGET].notna()].reset_index(drop=True)

    test["model_prediction"] = np.clip(pipeline.predict(test[INPUTS]), low, high)
    medians = train.groupby("brand")[TARGET].median()
    test["brand_median_prediction"] = test["brand"].map(medians).fillna(train[TARGET].median())
    # Error = prediction - actual, so a positive mean error means over-predicting.
    test["model_error"] = test["model_prediction"] - test[TARGET]
    test["baseline_error"] = test["brand_median_prediction"] - test[TARGET]

    results = [summarize("All test rows", test)]
    results.append(summarize("Handbags", test.loc[test["item_type"] == "Handbag"]))
    results.append(summarize("Other item types", test.loc[test["item_type"] != "Handbag"]))
    results = pd.DataFrame(results)

    OUT_DIR.mkdir(exist_ok=True)
    results.to_csv(OUT_DIR / "test_results.csv", index=False)
    keep = ["brand", "item_type", "condition", "age_band", "estimated_retail_price",
            TARGET, "model_prediction", "brand_median_prediction"]
    test[keep].round(2).to_csv(OUT_DIR / "test_predictions.csv", index=False)
    print(results.to_string(index=False))


if __name__ == "__main__":
    main()
