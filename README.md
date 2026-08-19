# NG59 Grounded RAG — Backend

FastAPI backend for a grounded medical RAG system over **NICE Guideline NG59**
(Low back pain and sciatica in over 16s), ported from the Day 1→Day 4 notebook.

## ⚠️ Before you do anything else

The original notebook has a Gemini API key hard-coded in plaintext (Cell 47 /
Cell 110). If that notebook was ever shared, committed, or uploaded anywhere —
**revoke that key in [Google AI Studio](https://aistudio.google.com/apikey)
now** and generate a new one. This backend never stores a key in code; it
only reads `GEMINI_API_KEY` from your local `.env` file (which is
git-ignored).

## 1. Setup

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env and paste your NEW Gemini key into GEMINI_API_KEY
```

## 2. Build the index

Either via the API:

```bash
uvicorn app.main:app --reload
curl -X POST http://localhost:8000/ingest -H "Content-Type: application/json" -d '{}'
```

or via the CLI (no server needed):

```bash
python scripts/build_index.py
```

This loads the PDF, cleans the text, chunks it (default 300/60, the
Day-2 winning config), tags each chunk with `chunk_id` / `section` / `page`,
embeds with `BAAI/bge-large-en-v1.5`, and persists to `data/chroma_db/`.

## 3. Ask a question

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What treatments are recommended for low back pain?"}'
```

Response shape:

```json
{
  "answer": { "...": "5Pillars.json-shaped object" },
  "refused": false,
  "top_score": 0.42,
  "schema_valid": true,
  "schema_error": null,
  "flagged_claims": []
}
```

`refused: true` means the retrieval score was worse than
`CONFIDENCE_THRESHOLD` — the system won't try to answer.
`flagged_claims` is the Day-4 word-overlap safety net; a non-empty list
means "worth a human look", not "definitely wrong" (see
`app/rag/claim_check.py` for why).

## 4. Recalibrate the confidence threshold (optional)

```bash
python scripts/calibrate_threshold.py
```

or `GET /eval/calibrate`. Recomputes the answerable-vs-unanswerable midpoint
threshold from Day 4, step 1, for the current embedding model/index. Paste
the printed value into `.env` as `CONFIDENCE_THRESHOLD`.

## 5. Run the benchmark

```bash
curl -X POST http://localhost:8000/eval -H "Content-Type: application/json" -d '{}'
```

or `python -c "..."` using `app.evaluation.benchmark_runner.run_benchmark`
directly. Reports `avg_precision_at_k` over retrieval rows and
`safety_pass_rate` over refusal rows in `data/benchmark/Day4_Starter_Benchmark.csv`.

## Project layout

```
backend/
  app/
    config.py              # env vars, paths, thresholds (pydantic-settings)
    ingestion/
      loader.py             # PDFPlumberLoader + text cleaning
      chunker.py             # RecursiveCharacterTextSplitter + chunk_id/section/page
    embeddings/
      model.py               # BAAI/bge-large-en-v1.5 wrapper (cached)
    vectorstore/
      chroma_store.py         # build/load persistent Chroma index
    rag/
      retriever.py             # similarity_search_with_score wrapper
      prompt_builder.py        # GROUNDING_SYSTEM_PROMPT + context/prompt builders
      generator.py              # Gemini call + JSON parsing
      schema_validator.py       # jsonschema validation against 5Pillars.json
      refusal.py                 # confidence-threshold refusal logic
      claim_check.py              # unsupported-claim word-overlap heuristic
      pipeline.py                  # ties it all together for /ask
    evaluation/
      benchmark_runner.py          # Day4_Starter_Benchmark.csv runner
      calibration.py                # answerable-vs-unanswerable threshold calibration
    api/
      deps.py                        # lazy singletons (embedding model, vector store)
      schemas.py                      # request/response models
      routes.py                        # /health /ingest /ask /eval /eval/calibrate
    main.py                             # FastAPI app
  schema/5Pillars.json
  data/raw/, data/benchmark/, data/chroma_db/ (git-ignored)
  scripts/build_index.py, scripts/calibrate_threshold.py
  requirements.txt
  .env.example
  .gitignore
```

## Design decisions carried over from the notebook (and why)

| Decision | Rationale |
|---|---|
| Chunking: 300 / 60 | Day 2 evaluation: Avg Precision@3 = 1.00, @5 = 0.87, beat 600/120 |
| `RETRIEVAL_K=3`, threshold default `0.74` | Matches notebook Day 3/4 defaults; recalibrate with `scripts/calibrate_threshold.py` |
| Chroma score = L2 distance, not similarity | Smaller is better; refusal rule is `top_score > threshold` throughout the codebase |
| Refusal answers skip schema validation | `5Pillars.json` requires `claims`/`citations` to have ≥1 item; refusals intentionally have 0. Refusals are built by our own code, not the model, so there's nothing to "verify against evidence" |
| `is_claim_supported` is a coarse heuristic | Notebook is explicit this doesn't prove medical correctness — it's a second safety net, expected to have false positives on short claims |

## Fixed since the notebook

1. **Plaintext API key** (Cell 47) → read from `.env` via `app/config.py`, never in code.
2. **`os.getenv(<the key itself>)` bug** (Cell 110) → passed the key *value* where an *env var name* was expected, silently failing auth. Fixed to read the correct settings field.
3. **Duplicated/broken context injection** in `GROUNDING_SYSTEM_PROMPT` → the notebook's `{context}` placeholder inside the system prompt was never `.format()`-ted, so the model saw the literal text `{context}` plus a second, real context block appended later. Now injected once, correctly.
4. **`check_unsupported_claims` referenced nonexistent keys** (`recommendation`, `evidence`, `confidence == "insufficient"`) that don't match the actual 5Pillars-shaped output (`answer`, `grounded`, `confidence ∈ {high, medium, low}`). Rewritten to match what the pipeline actually produces.
