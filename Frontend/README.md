# NG59 Grounded Assistant — Frontend

A complete frontend for the **NG59 RAG project** (Low Back Pain and Sciatica — NICE Guideline NG59), built with pure **HTML/CSS/JavaScript** with no build step, so you can open it directly.

## Running the Application

Open `index.html` in any browser — nothing needs to be installed.

All data (guideline chunks + benchmark questions) is embedded inside `app.js`, allowing the application to run directly from your computer using `file://` without requiring a server.

If you want to run it through a simple local server (optional):

```bash
cd ng59-frontend

python3 -m http.server 5500

# Open http://localhost:5500
```

## Two Operating Modes

### 1. Demo Mode — Default

A real **lexical retrieval system** (word-overlap based retrieval) runs directly in the browser over the actual NG59 recommendation text below.

The demo contains **45 chunks extracted from the PDF**, including the real section numbers and page numbers.

There is **no language model** involved in this mode. Answers are constructed directly from the retrieved chunks, and the refusal logic and confidence levels simulate the exact logic implemented in the notebook during **Day 3/4**.

* `retrieve()` ≈ `retrieve(vectordb, question, k)`
* Refusal threshold ≈ `CONFIDENCE_THRESHOLD`, calibrated using:
  `(max(answerable) + min(unanswerable)) / 2`
* `isClaimSupported()` ≈ `is_claim_supported()`

  * A word-overlap heuristic used as a second safety layer, not as a final judgment

### 2. Real Backend Connection Mode

From the **⚙ Settings** button at the top, enter the URL of the FastAPI backend we built previously.

Once configured, the frontend sends requests to the actual backend instead of using the local demo simulation.

## Expected Backend Contract

### `POST {API_BASE}/ask`

Request:

```json
{
  "question": "string",
  "k": 3
}
```

Response — it should match, or wrap, the structure of `5Pillars.json`:

```json
{
  "answer": "string",
  "claims": [
    {
      "text": "string",
      "supported_by": [
        "doc-ng59-ch-0020"
      ]
    }
  ],
  "citations": [
    {
      "chunk_id": "doc-ng59-ch-0020",
      "document": "NICE Guideline NG59",
      "section": "1.2.6",
      "page": 7
    }
  ],
  "grounded": true,
  "confidence": "high"
}
```

The frontend accepts the response in any of the following forms:

```json
{
  "answer": "...",
  "claims": [],
  "citations": [],
  "grounded": true,
  "confidence": "high"
}
```

or wrapped inside:

```json
{
  "result": {
    "answer": "...",
    "claims": [],
    "citations": [],
    "grounded": true,
    "confidence": "high"
  }
}
```

or:

```json
{
  "answer_json": {
    "answer": "...",
    "claims": [],
    "citations": [],
    "grounded": true,
    "confidence": "high"
  }
}
```

### `POST {API_BASE}/eval`

Runs the `Day4_Starter_Benchmark.csv` evaluation and returns results such as:

```json
{
  "results": [
    {
      "question": "...",
      "category": "...",
      "expected_source": "...",
      "correct_behavior": true,
      "precision_at_k": 1.0
    }
  ]
}
```

### `GET {API_BASE}/health`

Optional endpoint used only to verify the backend connection when saving the API settings.

> **CORS Note:** The backend must allow requests from the origin where the frontend is running. For development, you can temporarily allow `*` so that browser `fetch()` requests work correctly.

## Project Structure

```text
ng59-frontend/

├── index.html          — Main page (Arabic RTL)
├── styles.css          — Design system (IBM Plex Sans Arabic / Serif / Mono)
├── app.js              — All application logic + embedded NG59 and benchmark data
├── data/
│   ├── chunks.json     — Same chunk data, available for other uses such as
│   │                     seeding the real backend
│   └── benchmark.json  — Same Day4_Starter_Benchmark.csv questions in JSON format
└── README.md
```

## Demo Mode Data Accuracy

The **45 chunks** in `data/chunks.json` were manually extracted from the actual text of:

`low-back-pain-and-sciatica-in-over-16s.pdf`

They cover **pages 5–12** and recommendations **1.1.1 through 1.3.9**, with the correct page number assigned to each recommendation.

The three retrieval-focused benchmark questions in `Day4_Starter_Benchmark.csv` match the expected pages exactly:

* **Imaging** → Page 6
* **Belts / corsets** → Page 7
* **Acupuncture** → Page 8

Each expected page was verified by comparing the recommendation text against the corresponding PDF page.

## Possible Future Improvements

* Connect `data/chunks.json` directly as seed data for building the Chroma index in the backend instead of extracting the PDF at runtime.
* Add **streaming responses** using SSE if the backend supports it.
* Add an **Export Current Result** button that exports the current question result as JSON compatible with `5Pillars.json`.
