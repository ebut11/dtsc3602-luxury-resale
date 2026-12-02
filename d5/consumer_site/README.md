# D5 – Working application and tests

| | |
|---|---|
| **Website (Vercel)** | https://resale-lab-d5.vercel.app |
| **Model API (Modal)** | https://jaiamcgee--luxury-resale-d4-web.us-east.modal.run |
| **API docs** | https://jaiamcgee--luxury-resale-d4-web.us-east.modal.run/docs |

## What's here

```
frontend/index.html        the website (one page: form, results, loading and error states)
frontend/api/predict.js    Vercel function: POST /api/predict  -> Modal POST /predict
frontend/api/health.js     Vercel function: GET  /api/health   -> Modal GET  /health
postman/luxury_resale_D5.postman_collection.json   16 requests, 60 assertions
screenshots/               the website's states (result, loading, validation, API down, mobile)
build_postman.py           regenerates the Postman collection
dev_server.js              runs the site + functions locally, like Vercel does (testing only)
```

## How the site talks to the model

```
browser  ->  https://resale-lab-d5.vercel.app/api/predict  (Vercel function)  ->  Modal API /predict
```

The Modal API doesn't send CORS headers, so browsers block calls to it from any other website. The two small Vercel functions forward requests from the same domain instead. The model's answer, including its status code and error messages, comes back unchanged. To point the site at a different API, set `MODAL_API_URL` in the Vercel project's Environment Variables.

## What the site does

- **Tabs.** Price it, What changes it, Brand showdown, Compare, My closet, Goal finder and Guess game, each on its own tab. Arrow keys move between tabs, and links like `/#showdown` open a tab directly. Each tab shows which item it's about, with a Change item button.
- **Falling items.** Emojis drift down the background to match the item type: handbags 👜, jewelry 💍, shoes 👠, watches ⌚, accessories 🕶️. A header button turns them off, and they stay off for people whose device asks for reduced motion.
- **Flip the tag.** The tag flips over to a "Keep its value" card: how many dollars each condition grade adds or costs (from the model), how much the next age group costs for LV/Chanel, and care tips.
- **Save as image.** Draws the tag as a 1080×1350 PNG to download, or to share on a phone.
- **My closet.** Add pieces you own. It totals what your closet would list for, shows each piece's share in a stacked bar, and names the piece "doing the heavy lifting." Saved in the browser.
- **Goal finder.** Pick a dollar goal, item type and condition. For every brand, the model is searched (binary search over retail price, about 11 calls per brand) for the lowest retail price that would likely list for the goal. Results are ranked, and brands with too few examples can't win.
- **Guess game extras.** Confetti when you beat the model, and a win streak with your best.
- **Evening mode.** A dark theme that follows the device setting until you pick one in the header. Your choice is remembered.
- **Live hang tag.** The result is shown as a boutique price tag that re-prices automatically, about a third of a second after you change anything. It shows the dollar asking price, the % of retail, a gauge marking the brand's typical listing and the 83.3% ceiling, and the typical range (±10.5 points, the D3 cross-validated error).
- **Useful inputs.** There are brand tiles for the four big brands plus a list of the others, and item chips that only show types the brand has data for (with counts). Condition is a six-step slider with plain descriptions. Age chips work only for Louis Vuitton and Chanel. Retail price has a box and a slider, limited to $495–$14,800, the range the model was trained on. There are also four one-click examples.
- **What changes the price.** The model prices the same item in all six conditions, and at all four ages for LV and Chanel, and shows them as bars, with lines like "one grade nicer adds about $87." Clicking a bar switches the item to it.
- **What changes the price, three ways.** Condition, age (LV and Chanel), and a retail-price curve showing that pricier pieces keep a smaller share of retail.
- **Brand showdown.** The same piece (type, condition and price) is priced under every brand that sells it and ranked, with a verdict like "Chanel holds up best, about $165 more." Brands with under 30 examples are shown but can't win, and age is left out so the match is fair.
- **Compare before you buy.** Click an empty slot (or Add to compare on the tag) to save the current tag, change the tag, and add the next one, up to three. The piece that keeps the most of its price gets a ribbon. Saved items stay in your browser.
- **Guess the listing.** A game using 16 real listings from the training data. Guess the asking price with a slider, then see the real price, the live model's guess, and who was closer. The score is kept.
- **Share a tag.** The address bar always holds the current item, so Copy link shares exactly that tag.
- **Loading.** The tag shimmers while it waits. After 3.5 s it explains that Modal may be waking up (cold start). Stale answers are ignored, so a slow reply never overwrites a newer one.
- **Errors.** A bad price is flagged before anything is sent. The API's 422 messages are listed on the tag. API unreachable (502), timeout (504 or 50 s) and offline each get their own message and a Try again button. The header shows whether the live model is connected.
- **Warnings.** The tag warns about brands or items with under 30 training listings and predictions above 83.3%, and reminds you it's an asking price, not a sale price.

## Deploy (or redeploy) the website on Vercel

You need Node.js. Check with `node -v`; if it's missing, install the LTS version from nodejs.org.

```bash
cd d5/consumer_site/frontend     # from the repo root
npx vercel login          # opens the browser; sign in with GitHub
npx vercel --prod
```

Answer the questions like this:
- **Set up and deploy?** Yes
- **Which scope?** Your account
- **Link to existing project?** No
- **Project name:** `resale-lab-d5`
- **Directory:** `./`
- **Modify settings?** No

It ends with a **Production** URL. The short alias (https://resale-lab-d5.vercel.app) is the website URL. To publish changes later, run `npx vercel --prod` again from the same folder.

## Run the Postman tests

1. In Postman, click **Import** and choose `postman/luxury_resale_D5.postman_collection.json`.
2. Click the collection, open the **Variables** tab, and set `site_url` to your Vercel URL with no slash at the end. Click **Save**.
3. Click **Run** (the runner), keep both folders in order, and click **Run Luxury Resale – D5**.
4. Screenshot the summary (60 passed) and a couple of requests showing their green test results.

Folder 1 calls the Modal API directly. Folder 2 calls it through the website. The first request may take ~20 s if Modal is asleep; the tests allow up to 30 s.

## Test locally (optional)

```bash
python -m uvicorn d4.api:app --port 8000          # from the repo root
MODAL_API_URL=http://127.0.0.1:8000 node dev_server.js 3000
```

Then open http://127.0.0.1:3000.
