# SHL Assessment Recommendation System (GenAI Task ) by Geetanjali soni

This project implements the **Option 1** take-home assignment described in the PDF:
- Input: **natural language query** OR **job description text** OR **URL containing a JD**
- Output: **1–10** recommended **Individual Test Solutions** from the **SHL Product Catalogue** (excluding *Pre-packaged Job Solutions*)
- Required API formats per Appendix 2 are implemented.

Key requirements covered:
- Includes a **scraper** to crawl and store SHL catalogue data locally (required for evaluation).
- Provides a **/health** endpoint and **/recommend** endpoint with the **exact response structure** shown in the PDF.
- Includes **evaluation** (Mean Recall@10) using the provided Train-Set and **submission CSV generation** for Test-Set.

---

## API (Required)

### `GET /health`
Returns:
```json
{ "status": "healthy" }
```

### `POST /recommend`
Request body:
```json
{ "query": "I am hiring for Java developers who can also collaborate effectively with my business teams." }
```

Response body (shape):
```json
{
  "recommended_assessments": [
    {
      "url": "https://www.shl.com/solutions/products/product-catalog/view/...",
      "name": "Assessment name",
      "adaptive_support": "Yes",
      "description": "Detailed description",
      "duration": 30,
      "remote_support": "Yes",
      "test_type": ["Knowledge & Skills", "Personality & Behavior"]
    }
  ]
}
```

---

## Quickstart (Local)

### 1) Create & activate venv
**Windows (PowerShell)**
```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
python -m venv .venv
source .venv/bin/activate
```

### 2) Install deps
```bash
pip install -r requirements.txt
```

### 3) Build the catalogue (Scrape SHL website)
> Required by the assignment. You must scrape and store the catalogue.

```bash
python -m app.scraper --out data/shl_catalogue.csv
```

After scraping, verify the file exists:
- `data/shl_catalogue.csv`

### 4) Run API
```bash
python run.py
```

Docs:
- Swagger: `http://localhost:8000/docs`

---

## Optional: LLM Query Understanding (Gemini)

If you set `GEMINI_API_KEY`, the system will use Gemini to extract query signals (hard vs soft skills + keywords).
Otherwise it uses a deterministic heuristic (still works without any API keys).

**Windows (PowerShell)**
```bash
$env:GEMINI_API_KEY="YOUR_KEY"
python run.py
```

**macOS/Linux**
```bash
export GEMINI_API_KEY="YOUR_KEY"
python run.py
```

---

## Evaluation (Mean Recall@10)

Using the provided `Gen_AI Dataset.xlsx` Train-Set:

```bash
python scripts/evaluate.py --catalogue data/shl_catalogue.csv --dataset "Gen_AI Dataset.xlsx" --k 10
```

---

## Generate Submission CSV (Appendix 3 format)

This creates a CSV with repeated rows of (Query, Assessment_url) for the Test-Set:

```bash
python scripts/generate_submission_csv.py --catalogue data/shl_catalogue.csv --dataset "Gen_AI Dataset.xlsx" --out submission.csv --k 10
```

---

## Notes
- The scraper is written to be easy to adjust if SHL changes page structure.
- The recommender uses TF‑IDF cosine similarity and adds a **balance heuristic** when a query spans both hard and soft skill requirements (as required in the PDF example).

