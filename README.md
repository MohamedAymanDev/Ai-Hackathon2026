# 🩺 NG59 Grounded RAG Assistant

### AI Clinical Decision Support using Retrieval-Augmented Generation

An end-to-end **grounded RAG system** built around the **NICE Guideline NG59 — Low back pain and sciatica in over 16s: assessment and management**.

The system retrieves relevant evidence from the clinical guideline and uses it to generate **grounded, structured answers with citations**, while applying confidence-based refusal and unsupported-claim detection to reduce hallucinations.

> **Core idea:**
> **Retrieve evidence first. Generate the answer second.**

---

## 🎯 Project Overview

Large Language Models can generate fluent answers even when they do not have reliable evidence for their claims.

This project addresses that problem by building a **grounded Retrieval-Augmented Generation pipeline** where the model is expected to answer from retrieved evidence contained in the NICE NG59 guideline.

The system supports:

* 📄 Clinical document ingestion
* ✂️ Text cleaning and intelligent chunking
* 🧠 Semantic embeddings
* 🔎 Top-K vector retrieval
* 🤖 Grounded answer generation
* 📚 Citation validation
* 🛡️ Unsupported-claim detection
* 🚫 Confidence-based refusal
* 📊 Retrieval evaluation
* 🎯 Confidence threshold calibration
* ⚡ FastAPI backend
* 🧪 Benchmark evaluation

---

# 🏗️ System Architecture

## 1. Indexing Pipeline

The clinical guideline is transformed into searchable knowledge:

```text
NICE NG59 PDF
      │
      ▼
PDF Parsing
      │
      ▼
Text Cleaning
      │
      ▼
Chunking
      │
      ▼
Embeddings
      │
      ▼
ChromaDB
```

### Indexing Configuration

| Component       | Configuration            |
| --------------- | ------------------------ |
| Document        | NICE Guideline NG59      |
| Pages           | 22                       |
| Chunk Size      | 300                      |
| Chunk Overlap   | 60                       |
| Embedding Model | `BAAI/bge-large-en-v1.5` |
| Vector Store    | ChromaDB                 |
| Retrieval       | Similarity Search        |

The **300 / 60** chunking configuration was selected based on the Day-2 retrieval evaluation.

---

# 🔎 2. Query Pipeline

When a user asks a question:

```text
User Question
      │
      ▼
Question Embedding
      │
      ▼
Semantic Search
      │
      ▼
Top-K Retrieved Chunks
      │
      ▼
Grounded Prompt
      │
      ▼
Gemini
      │
      ▼
Structured Answer
      │
      ├── Citation Validation
      ├── Unsupported Claim Check
      └── Confidence / Refusal
              │
              ▼
          Final Response
```

The default retrieval configuration is:

```text
RETRIEVAL_K = 3
CONFIDENCE_THRESHOLD = 0.74
```

---

# 🧠 Grounded Generation

The LLM does not receive the question alone.

Instead, the system provides the model with relevant evidence retrieved from the NICE guideline.

Conceptually:

```text
Question
+
Retrieved Evidence
        ↓
      Gemini
        ↓
Grounded Answer
        +
    Citations
```

This helps keep generated answers tied to the source document rather than relying only on the model's internal knowledge.

---

# 📚 Citation & Claim Validation

The generated answer is checked using multiple safety mechanisms.

### Citation Validation

The system verifies that generated citations follow the expected structure and correspond to retrieved document information.

Each chunk contains metadata such as:

```text
document
doc_title
doc_topic
chunk_id
section
page
```

Example:

```text
document: NICE Guideline NG59
section: Assessment
page: 8
chunk_id: doc-ng59-ch-0042
```

### Unsupported Claim Detection

The project also includes a lightweight word-overlap heuristic to flag potentially unsupported claims.

⚠️ This is intentionally treated as a **safety net**, not as proof of medical correctness.

A flagged claim means:

> **“Worth a human review.”**

It does **not** automatically mean the claim is incorrect.

---

# 🛡️ Confidence-Based Refusal

One of the core safety mechanisms is the ability to refuse an answer when retrieval confidence is insufficient.

```text
             Retrieved Evidence
                    │
                    ▼
              Retrieval Score
                    │
          ┌─────────┴─────────┐
          │                   │
     Sufficient          Insufficient
       Evidence             Evidence
          │                   │
          ▼                   ▼
   Grounded Answer        Safe Refusal
          ✓                   ⚠
```

The project uses a calibrated confidence threshold.

### Default

```text
CONFIDENCE_THRESHOLD = 0.74
```

If the retrieval score does not satisfy the configured threshold, the system refuses to generate an answer.

> The threshold is a project-specific calibration value, not a universal medical confidence score.

---

# 📊 Evaluation

The system was evaluated at both the **retrieval** and **safety** levels.

## Retrieval Results

The selected chunking configuration was:

### `300 / 60`

Evaluation results:

| Metric      |    Result |
| ----------- | --------: |
| Precision@3 | **1.000** |
| Precision@5 | **0.867** |

The 300/60 configuration outperformed the evaluated 600/120 configuration.

---

## 🧪 Answerable vs Unanswerable Benchmark

The Day-4 benchmark was used to evaluate separation between answerable and unanswerable queries.

| Query Type   |    Observed Range |
| ------------ | ----------------: |
| Answerable   | **0.441 – 0.556** |
| Unanswerable | **0.923 – 0.937** |

These values are used for **project-level benchmark analysis** and should not be interpreted as clinical accuracy or medical performance.

---

# 🔄 Threshold Calibration

The project includes a calibration step for selecting the confidence threshold.

Run:

```bash
python scripts/calibrate_threshold.py
```

Or use:

```text
GET /eval/calibrate
```

The calibration process recomputes the answerable-vs-unanswerable midpoint threshold for the current embedding model and index.

After calibration, update:

```env
CONFIDENCE_THRESHOLD=YOUR_VALUE
```

in your local `.env`.

---

# 🚀 Tech Stack

## AI & LLM

* Google Gemini
* Generative AI
* Structured Generation

## RAG & Retrieval

* LangChain
* Sentence Transformers
* `BAAI/bge-large-en-v1.5`
* ChromaDB
* Semantic Search
* Embeddings
* Top-K Retrieval

## Document Processing

* PDFPlumber
* RecursiveCharacterTextSplitter
* Text Cleaning
* Metadata Extraction

## Backend

* Python
* FastAPI
* Uvicorn
* Pydantic Settings

## Evaluation

* Precision@K
* Retrieval Evaluation
* Benchmark Testing
* Confidence Calibration
* Citation Validation
* Unsupported Claim Detection

---

# 📁 Project Structure

```text
backend/
│
├── app/
│   ├── config.py
│   │
│   ├── ingestion/
│   │   ├── loader.py
│   │   └── chunker.py
│   │
│   ├── embeddings/
│   │   └── model.py
│   │
│   ├── vectorstore/
│   │   └── chroma_store.py
│   │
│   ├── rag/
│   │   ├── retriever.py
│   │   ├── prompt_builder.py
│   │   ├── generator.py
│   │   ├── schema_validator.py
│   │   ├── refusal.py
│   │   ├── claim_check.py
│   │   └── pipeline.py
│   │
│   ├── evaluation/
│   │   ├── benchmark_runner.py
│   │   └── calibration.py
│   │
│   ├── api/
│   │   ├── deps.py
│   │   ├── schemas.py
│   │   └── routes.py
│   │
│   └── main.py
│
├── schema/
│   └── 5Pillars.json
│
├── data/
│   ├── raw/
│   ├── benchmark/
│   └── chroma_db/
│
├── scripts/
│   ├── build_index.py
│   └── calibrate_threshold.py
│
├── requirements.txt
├── .env.example
└── .gitignore
```

---

# ⚙️ Installation & Setup

## 1. Clone the Repository

```bash
git clone https://github.com/MohamedAymanDev/Ai-Hackathon2026.git
cd Ai-Hackathon2026/backend
```

---

## 2. Create a Virtual Environment

### Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### Linux / macOS

```bash
python -m venv .venv
source .venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Configure Environment Variables

Create a local `.env` file:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Then configure:

```env
GEMINI_API_KEY=your_new_api_key
CONFIDENCE_THRESHOLD=0.74
RETRIEVAL_K=3
```

### 🔐 API Key Security

**Never commit `.env` to GitHub.**

The API key is loaded from environment variables and is intentionally excluded from version control.

If an API key has ever been exposed publicly, **revoke it immediately and generate a new one.**

---

# 📚 Build the Vector Index

You can build the ChromaDB index either through the API or CLI.

## Option 1 — CLI

```bash
python scripts/build_index.py
```

This will:

1. Load the NICE NG59 PDF
2. Extract the text
3. Clean the text
4. Split it into chunks
5. Generate embeddings
6. Add metadata
7. Persist the ChromaDB index

The resulting index is stored in:

```text
data/chroma_db/
```

---

## Option 2 — API

Start the server:

```bash
uvicorn app.main:app --reload
```

Then run:

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{}'
```

---

# ▶️ Run the Backend

Start FastAPI:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://localhost:8000
```

FastAPI documentation:

```text
http://localhost:8000/docs
```

---

# 🔌 API Endpoints

| Method | Endpoint          | Purpose                           |
| ------ | ----------------- | --------------------------------- |
| GET    | `/health`         | Check backend status              |
| POST   | `/ingest`         | Build / ingest the document index |
| POST   | `/ask`            | Ask a grounded question           |
| POST   | `/eval`           | Run benchmark evaluation          |
| GET    | `/eval/calibrate` | Recalculate confidence threshold  |

---

# 💬 Ask a Question

Example request:

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"What treatments are recommended for low back pain?"}'
```

Example response structure:

```json
{
  "answer": {
    "...": "5Pillars.json-shaped object"
  },
  "refused": false,
  "top_score": 0.42,
  "schema_valid": true,
  "schema_error": null,
  "flagged_claims": []
}
```

### Response Fields

| Field            | Description                                              |
| ---------------- | -------------------------------------------------------- |
| `answer`         | Structured grounded response                             |
| `refused`        | Whether the system refused to answer                     |
| `top_score`      | Best retrieval distance                                  |
| `schema_valid`   | Whether the generated answer matches the expected schema |
| `schema_error`   | Schema validation error, if any                          |
| `flagged_claims` | Potentially unsupported claims requiring review          |

---

# 🧪 Run the Benchmark

Using the API:

```bash
curl -X POST http://localhost:8000/eval \
  -H "Content-Type: application/json" \
  -d '{}'
```

The benchmark is located at:

```text
data/benchmark/Day4_Starter_Benchmark.csv
```

The evaluation reports:

* Average Precision@K
* Safety pass rate for refusal rows

---

# 🧩 Schema Validation

Generated answers are validated against:

```text
schema/5Pillars.json
```

The schema defines the expected structure of the grounded response.

Refusal responses intentionally skip normal answer schema validation because refusals are generated directly by the application and do not contain the required evidence/claim fields.

---

# 🔧 Important Design Decisions

| Decision                 | Reason                                                           |
| ------------------------ | ---------------------------------------------------------------- |
| **300 / 60 chunking**    | Best evaluated retrieval configuration                           |
| **RETRIEVAL_K = 3**      | Matches the Day-3/Day-4 project configuration                    |
| **Threshold ≈ 0.74**     | Project-specific calibrated default                              |
| **Chroma distance**      | Chroma returns L2 distance; lower values indicate closer matches |
| **Safe refusal**         | Prevents generation when retrieval evidence is insufficient      |
| **Claim checker**        | Provides an additional lightweight safety signal                 |
| **Structured JSON**      | Makes generated responses easier to validate programmatically    |
| **Metadata-rich chunks** | Enables traceability and citation generation                     |

---

# 🐛 Important Fixes from the Original Notebook

Several issues discovered during the original notebook implementation were fixed in the backend.

### 1. API Key Security

The original notebook contained a Gemini API key in plaintext.

The backend now reads:

```env
GEMINI_API_KEY
```

from `.env`.

---

### 2. Environment Variable Bug

The original implementation incorrectly passed an API key value where an environment-variable name was expected.

The backend now reads the configured API key correctly.

---

### 3. Context Injection

The original grounding prompt contained a `{context}` placeholder that was not correctly formatted before being sent to the model.

This resulted in duplicated / incorrect context injection.

The backend now injects retrieved context once and correctly.

---

### 4. Claim Checker

The original claim checker expected fields that did not match the actual `5Pillars.json` output structure.

It was rewritten to work with the actual response structure:

```text
answer
grounded
confidence
```

with:

```text
confidence ∈ {high, medium, low}
```

---

# 🔐 Safety & Limitations

This project is a **technical RAG prototype** and is not a certified medical system.

It should NOT be considered:

* A medical diagnosis system
* A replacement for healthcare professionals
* Clinically validated software
* A production medical device

The claim-checking mechanism is a lightweight heuristic and may produce false positives or false negatives.

The retrieval and benchmark metrics represent **project evaluation results**, not clinical effectiveness.

---

# 🚧 Future Improvements

Potential future improvements include:

* 🔍 More advanced retrieval strategies
* 🧠 Hybrid keyword + vector search
* 🔄 Re-ranking retrieved chunks
* 📚 Multi-document clinical knowledge bases
* 🧪 Larger evaluation benchmarks
* 📈 More robust claim-level evaluation
* 🎯 Improved confidence calibration
* 🛡️ Stronger factuality verification
* ⚡ Streaming responses
* 👤 Authentication and access control
* 📊 Retrieval observability and monitoring
* 🚀 Production deployment

---

# 🎓 What I Learned

Through this project, I gained practical experience with:

* Building RAG systems from scratch
* PDF document processing
* Text chunking strategies
* Embedding models
* Vector databases
* Semantic retrieval
* Grounded generation
* Structured LLM outputs
* Citation validation
* Confidence-based refusal
* Retrieval evaluation
* Benchmark design
* Threshold calibration
* FastAPI backend development
* AI system reliability and safety

---

# 👨‍💻 Author

**Mohamed Ayman Yahya**

**Aspiring Machine Learning Engineer | Artificial Intelligence Student**

📍 El Daqahlia, Egypt

### Connect

* GitHub: `MohamedAymanDev`
* LinkedIn: `Mohamed Ayman`

---

# ⭐ Project Philosophy

> **A useful AI system should not only know how to answer — it should know when the evidence is not enough to answer.**

**NG59 Grounded RAG Assistant** was built with that principle in mind.

**Retrieve. Ground. Validate. Refuse when necessary.**
