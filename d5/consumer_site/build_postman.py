"""Builds postman/luxury_resale_D5.postman_collection.json (Postman Collection v2.1)."""
import json
from pathlib import Path

GUCCI = {"brand": "Gucci", "item_type": "Handbag", "condition": "Very Good", "age_band": None, "estimated_retail_price": 2000}


def body(d):
    return {"mode": "raw", "raw": json.dumps(d, indent=2), "options": {"raw": {"language": "json"}}}


def req(name, method, base, path, test, data=None, desc=""):
    host = "{{" + base + "}}"
    r = {"method": method, "header": [{"key": "Content-Type", "value": "application/json"}] if data is not None else [],
         "url": {"raw": f"{host}/{path}", "host": [host], "path": path.split("/")}, "description": desc}
    if data is not None:
        r["body"] = body(data)
    return {"name": name, "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": test.strip().splitlines()}}],
            "request": r}


COMMON = """
pm.test("Responds within 30 s (allows a Modal cold start)", () => pm.expect(pm.response.responseTime).to.be.below(30000));
"""
PRED_SHAPE = """
const j = pm.response.json();
pm.test("Status 200", () => pm.response.to.have.status(200));
pm.test("Returns JSON with both prediction fields as numbers", () => {
  pm.expect(j).to.have.all.keys("predicted_percentage", "predicted_asking_price");
  pm.expect(j.predicted_percentage).to.be.a("number");
  pm.expect(j.predicted_asking_price).to.be.a("number");
});
pm.test("Asking price = retail x percentage / 100 (rounded to cents)", () => {
  const retail = JSON.parse(pm.request.body.raw).estimated_retail_price;
  pm.expect(j.predicted_asking_price).to.be.closeTo(Math.round(retail * j.predicted_percentage) / 100, 0.011);
});
"""


def error_test(field_hint):
    return COMMON + f"""
pm.test("Status 422 (invalid input is rejected)", () => pm.response.to.have.status(422));
pm.test("Error explains which field is wrong", () => {{
  const d = pm.response.json().detail;
  pm.expect(d).to.be.an("array").that.is.not.empty;
  pm.expect(JSON.stringify(d)).to.include("{field_hint}");
}});
"""


api = [
    req("Health check", "GET", "api_url", "health", COMMON + """
pm.test("Status 200", () => pm.response.to.have.status(200));
pm.test("Model is ready", () => pm.expect(pm.response.json().status).to.eql("ready"));
""", desc="The model is loaded and the API is up."),
    req("Predict – Gucci handbag (D4 verified example)", "POST", "api_url", "predict", COMMON + PRED_SHAPE + """
pm.test("Matches the D4 local-vs-deployed check: 56.906304%", () => pm.expect(j.predicted_percentage).to.be.closeTo(56.906304, 0.0001));
pm.test("Asking price is $1,138.13", () => pm.expect(j.predicted_asking_price).to.eql(1138.13));
pm.collectionVariables.set("gucci_direct_pct", j.predicted_percentage);
""", GUCCI, "Same input used in D4 to verify the saved model and the deployed API agree."),
    req("Predict – Louis Vuitton handbag, Excellent, 5 or less years", "POST", "api_url", "predict", COMMON + PRED_SHAPE + """
pm.test("Prediction is a sensible share of retail (0–100%)", () => pm.expect(j.predicted_percentage).to.be.within(0, 100));
pm.test("Matches the saved model: 79.577818%", () => pm.expect(j.predicted_percentage).to.be.closeTo(79.577818, 0.0001));
pm.collectionVariables.set("lv_new_pct", j.predicted_percentage);
""", {"brand": "Louis Vuitton", "item_type": "Handbag", "condition": "Excellent", "age_band": "5 or less", "estimated_retail_price": 2350}),
    req("Predict – same LV handbag, Over 20 years", "POST", "api_url", "predict", COMMON + PRED_SHAPE + """
pm.test("Older item is predicted lower than the same item at 5 or less years", () =>
  pm.expect(j.predicted_percentage).to.be.below(Number(pm.collectionVariables.get("lv_new_pct"))));
""", {"brand": "Louis Vuitton", "item_type": "Handbag", "condition": "Excellent", "age_band": "Over 20", "estimated_retail_price": 2350},
        "Checks the model behaves sensibly: age lowers the asking ratio (D2/D3 finding)."),
    req("Predict – same LV handbag, Fair condition", "POST", "api_url", "predict", COMMON + PRED_SHAPE + """
pm.test("Worse condition is predicted lower than Excellent", () =>
  pm.expect(j.predicted_percentage).to.be.below(Number(pm.collectionVariables.get("lv_new_pct"))));
""", {"brand": "Louis Vuitton", "item_type": "Handbag", "condition": "Fair", "age_band": "5 or less", "estimated_retail_price": 2350}),
    req("Predict – Chanel handbag, Great, 11-20 years, $8,200", "POST", "api_url", "predict", COMMON + PRED_SHAPE + """
pm.test("Prediction is a sensible share of retail (0–100%)", () => pm.expect(j.predicted_percentage).to.be.within(0, 100));
""", {"brand": "Chanel", "item_type": "Handbag", "condition": "Great", "age_band": "11-20", "estimated_retail_price": 8200}),
    req("Error – missing retail price", "POST", "api_url", "predict", error_test("estimated_retail_price"),
        {"brand": "Gucci", "item_type": "Handbag", "condition": "Very Good"}),
    req("Error – negative retail price", "POST", "api_url", "predict", error_test("greater_than"),
        {**GUCCI, "estimated_retail_price": -50}),
    req("Error – retail price is text", "POST", "api_url", "predict", error_test("estimated_retail_price"),
        {**GUCCI, "estimated_retail_price": "two thousand"}),
    req("Error – unexpected extra field", "POST", "api_url", "predict", error_test("extra_forbidden"),
        {**GUCCI, "color": "black"}),
    req("Error – wrong method (GET /predict)", "GET", "api_url", "predict", COMMON + """
pm.test("Status 405 (predict only accepts POST)", () => pm.response.to.have.status(405));
"""),
]

site = [
    req("Website loads", "GET", "site_url", "", COMMON + """
pm.test("Status 200", () => pm.response.to.have.status(200));
pm.test("Serves the Resale Lab page", () => {
  pm.expect(pm.response.headers.get("Content-Type")).to.include("text/html");
  pm.expect(pm.response.text()).to.include("What would it list for on resale?");
});
"""),
    req("Website → API health", "GET", "site_url", "api/health", COMMON + """
pm.test("Status 200", () => pm.response.to.have.status(200));
pm.test("Website reaches the live model", () => pm.expect(pm.response.json().status).to.eql("ready"));
"""),
    req("Website → API predict (Gucci)", "POST", "site_url", "api/predict", COMMON + PRED_SHAPE + """
pm.test("Website returns the same prediction as calling the Modal API directly", () =>
  pm.expect(j.predicted_percentage).to.be.closeTo(Number(pm.collectionVariables.get("gucci_direct_pct")), 1e-9));
""", GUCCI, "The website's /api/predict forwards to the Modal API (the Modal API has no CORS headers, so browsers can't call it directly)."),
    req("Website → API passes validation errors through", "POST", "site_url", "api/predict", error_test("greater_than"),
        {**GUCCI, "estimated_retail_price": -50}),
    req("Website → wrong method", "GET", "site_url", "api/predict", COMMON + """
pm.test("Status 405", () => pm.response.to.have.status(405));
"""),
]

collection = {
    "info": {
        "name": "Luxury Resale – D5 (Group 12)",
        "description": ("Tests for the deployed model API on Modal and the Vercel website that calls it.\n\n"
                        "Run the whole collection with Run collection. Folder 1 must run before folder 2 "
                        "(it saves the direct-API prediction that folder 2 compares against).\n\n"
                        "Set the collection variable site_url to the Vercel website URL before running."),
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    "item": [
        {"name": "1 · Modal API (direct)", "item": api},
        {"name": "2 · Website (Vercel → Modal)", "item": site},
    ],
    "variable": [
        {"key": "api_url", "value": "https://jaiamcgee--luxury-resale-d4-web.us-east.modal.run"},
        {"key": "site_url", "value": "https://resale-lab-d5.vercel.app"},
        {"key": "gucci_direct_pct", "value": ""},
        {"key": "lv_new_pct", "value": ""},
    ],
}
out = Path(__file__).parent / "postman" / "luxury_resale_D5.postman_collection.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(collection, indent=2))
n_tests = sum(s.count("pm.test(") for f in collection["item"] for i in f["item"] for s in ["\n".join(i["event"][0]["script"]["exec"])])
print(f"Wrote {out.name}: {sum(len(f['item']) for f in collection['item'])} requests, {n_tests} assertions")
