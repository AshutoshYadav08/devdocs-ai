# DevDocs AI — Grounded Documentation RAG Assistant

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.128-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-16-000000?logo=next.js&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Qdrant](https://img.shields.io/badge/Qdrant-Vector_DB-DC244C)
![FastEmbed](https://img.shields.io/badge/FastEmbed-ONNX_CPU-FF6F00)
![OpenAI](https://img.shields.io/badge/OpenAI-gpt--4.1--mini-412991?logo=openai&logoColor=white)

**DevDocs AI** is a full-stack Retrieval-Augmented Generation (RAG) application built for querying technical documentation with verifiable source citations and zero-hallucination guardrails.

Unlike naive single-pass vector search wrappers, DevDocs AI implements a **two-stage retrieval pipeline** (local ONNX Bi-Encoder candidate retrieval + Cross-Encoder precision reranking), **dual-threshold confidence abstention** to short-circuit unanswerable questions before invoking the LLM, **idempotent multi-format ingestion**, and an **automated evaluation suite** (`Hit@K`, `MRR`, and abstention confusion matrices).

---

## Screenshots

### Grounded Q&A with Source Citations
![Chat Interface](docs/screenshots/chat-interface.png)
_Grounded answer generation with clickable chunk-level citations — note how the assistant answers supported facts (PostgreSQL + Redis caching) while explicitly stating what the documentation does not mention, rather than hallucinating._

### Multi-Format Knowledge Base Sidebar
<img src="docs/screenshots/document-sidebar.png" alt="Document Upload & Knowledge Base Sidebar" width="300" />

_Upload, index, and manage heterogeneous technical documents (`.pdf`, `.docx`, `.md`, `.txt`, `.csv`) in one place._

---

## Key Engineering Highlights

- **Multi-Format Ingestion & Lifecycle Management:** Upload, list, and delete `.pdf`, `.docx`, `.md`, `.txt`, and `.csv` documents via REST API or UI. Deterministic `UUIDv5` point IDs ensure re-uploading a document cleanly overwrites existing vectors without creating duplicate chunks.
- **Two-Stage Retrieval (Bi-Encoder + Cross-Encoder):**
  1. **Candidate Generation:** Embeds queries locally on CPU using `BAAI/bge-small-en-v1.5` (384-dim ONNX via FastEmbed) and retrieves the Top-20 cosine-similar chunks from persistent **Qdrant** storage.
  2. **Precision Reranking:** Re-scores query–chunk pairs jointly with a Cross-Encoder (`Xenova/ms-marco-MiniLM-L-6-v2`) to surface the Top-5 contextually accurate passages.
- **Hybrid Search Exploration & Benchmarking:** Includes a `BM25` + Semantic **Weighted Reciprocal Rank Fusion (RRF)** retriever (`hybrid_retriever.py`) benchmarked directly against dense and reranked pipelines.
- **Dual-Threshold Hallucination Guardrail (Abstention):** `has_sufficient_context()` validates both the peak bi-encoder cosine score and peak cross-encoder logit score against calibrated thresholds. Out-of-domain queries short-circuit immediately—saving LLM API latency/cost and preventing fabricated answers.
- **Dynamic Context Margin Filtering:** Prunes trailing low-confidence chunks whose reranker score falls outside a configurable margin (`CONTEXT_SCORE_MARGIN`) of the top passage before prompt assembly.
- **Quantitative Evaluation Framework:** Dedicated evaluation scripts measure retrieval quality (`Hit@1`, `Hit@3`, `Hit@5`, `MRR`) and abstention reliability (`TP`, `TN`, `FP`, `FN`, accuracy, false-abstention rate, hallucination-risk rate).

---

## System Architecture

```mermaid
flowchart TD
    subgraph Frontend ["Frontend (Next.js 16 + React 19 + Tailwind CSS 4)"]
        Sidebar["Document Sidebar (Upload / List / Delete)"]
        Chat["Chat Interface + Expandable Source Cards"]
    end

    subgraph Backend ["Backend API (FastAPI)"]
        DocRouter["/documents Router"]
        QueryRouter["/query Router"]
        DocService["Document Service & Extractors (PDF, DOCX, MD, TXT, CSV)"]
        Chunker["Sentence-Aware Chunker + UUIDv5 ID Generator"]
        Retriever["Two-Stage Reranked Retriever"]
        Confidence["Dual-Threshold Abstention Gate"]
        PromptBuilder["Context & Grounded Prompt Builder"]
    end

    subgraph Models ["Local ONNX Inference & Cloud LLM"]
        BiEncoder["FastEmbed Bi-Encoder (BAAI/bge-small-en-v1.5)"]
        CrossEncoder["FastEmbed Cross-Encoder (Xenova/ms-marco-MiniLM-L-6-v2)"]
        OpenAI["OpenAI Responses API (gpt-4.1-mini)"]
    end

    subgraph Storage ["Persistent Local Storage"]
        Disk[("Raw Files (backend/data/documents)")]
        Qdrant[("Qdrant Vector DB (backend/db/qdrant)")]
    end

    %% Ingestion Pipeline
    Sidebar -- "POST /documents/" --> DocRouter
    DocRouter --> Disk
    DocRouter --> DocService --> Chunker
    Chunker --> BiEncoder --> Qdrant

    %% Query Pipeline
    Chat -- "POST /query/" --> QueryRouter --> Retriever
    Retriever -- "1. Embed Query" --> BiEncoder
    BiEncoder -- "2. Top-20 Cosine Search" --> Qdrant
    Qdrant -- "3. Candidate Chunks" --> CrossEncoder
    CrossEncoder -- "4. Top-5 Reranked" --> Confidence
    Confidence -- "Below Threshold" --> Chat
    Confidence -- "Sufficient Context" --> PromptBuilder
    PromptBuilder --> OpenAI --> QueryRouter --> Chat
```

---

## Tech Stack & Architectural Rationale

| Layer | Technology | Why It Was Chosen |
| :--- | :--- | :--- |
| **Frontend UI** | Next.js 16 (App Router), React 19, TypeScript 5, Tailwind CSS 4 | Fast, type-safe reactive chat interface with collapsible source citation cards and real-time document management. |
| **Backend API** | FastAPI, Uvicorn, Pydantic v2 | Async-ready REST API, automatic OpenAPI/Swagger documentation, lifespan-managed ML model singletons, and strict request validation. |
| **Dense Embeddings** | FastEmbed (`BAAI/bge-small-en-v1.5`, 384-dim) | Quantized ONNX runtime executes rapidly on CPU—eliminating external embedding API latency, rate limits, and cost. |
| **Cross-Encoder Reranker** | FastEmbed (`Xenova/ms-marco-MiniLM-L-6-v2`) | Full query–passage cross-attention dramatically improves Top-K precision over bi-encoder cosine similarity alone. |
| **Vector Database** | Qdrant (`qdrant-client`, local persistent mode) | Purpose-built HNSW vector indexing and payload metadata filtering (`metadata.document_id`) for fast search and clean per-document deletion without external Docker overhead during local dev. |
| **Lexical / Hybrid Search** | `rank-bm25` + Weighted Reciprocal Rank Fusion | Captures exact identifier/keyword matches alongside dense semantic vectors during retrieval benchmarking. |
| **LLM Generation** | OpenAI API (`gpt-4.1-mini`) | Low-latency, high-instruction-adherence model paired with a strict context-only system prompt. |
| **Document Parsing** | `pypdf`, `python-docx`, native UTF-8 readers | Lightweight extraction pipeline supporting `.pdf`, `.docx`, `.md`, `.txt`, and `.csv`. |

---

## Repository Structure

```text
devdocs-ai/
├── README.md
├── architecture.md                  # Detailed data-flow breakdown
├── QnA.md                           # 50 architectural & RAG design Q&As
├── requirements.txt                 # Python backend dependencies
├── backend/
│   ├── .env.example                 # Environment variable template
│   ├── app.py                       # FastAPI application entrypoint & lifespan hooks
│   ├── main.py                      # CLI workflow dispatcher (ingest | query | evaluate)
│   ├── app_core/
│   │   ├── config.py                # Retrieval, reranking & abstention hyperparameters
│   │   └── state.py                 # Lifespan singleton state (models & vector store)
│   ├── routers/
│   │   ├── documents.py             # POST / GET / DELETE /documents endpoints
│   │   └── query.py                 # POST /query RAG endpoint
│   ├── services/
│   │   └── document_service.py      # File persistence, ingestion & deletion orchestration
│   ├── document_loader.py           # PDF, DOCX, MD, TXT, CSV text extraction & cleaning
│   ├── chunker.py                   # Sentence-aware chunking
│   ├── id_generator.py              # Deterministic UUIDv5 chunk IDs
│   ├── embeddings.py                # FastEmbed Bi-Encoder wrapper
│   ├── vector_store.py              # Persistent Qdrant client wrapper
│   ├── retriever.py                 # Baseline semantic retriever
│   ├── bm25_retriever.py            # Lexical BM25 retriever
│   ├── hybrid_retriever.py          # Semantic + BM25 Weighted RRF retriever
│   ├── reranker.py                  # Cross-Encoder reranker wrapper
│   ├── reranked_retriever.py        # Production two-stage (Bi-Encoder + Cross-Encoder) retriever
│   ├── confidence.py                # Dual-threshold abstention logic
│   ├── context_filter.py            # Dynamic reranker score-margin filter
│   ├── context_builder.py           # Formats surviving chunks with source metadata
│   ├── prompt.py                    # Strict grounded RAG prompt template
│   ├── llm.py                       # OpenAI Responses API client
│   ├── response_builder.py          # API response + citation serializer
│   ├── evaluation_dataset.json      # Labeled benchmark queries (answerable & unanswerable)
│   ├── evaluate_metrics.py          # Semantic vs. Hybrid Hit@K and MRR benchmark
│   ├── evaluate_reranker.py         # Cross-Encoder reranked pipeline benchmark
│   ├── evaluate_abstention.py       # Hallucination / abstention confusion-matrix evaluator
│   └── tune_threshold.py            # Confidence threshold calibration script
└── frontend/
    ├── package.json
    └── src/
        ├── app/
        │   ├── layout.tsx
        │   └── page.tsx             # Split-pane layout (Sidebar + Chat)
        └── components/
            ├── DocumentSidebar.tsx  # File upload, document list & one-click delete
            ├── ChatInterface.tsx    # Question/answer stream, loading states & citations
            └── SourceCard.tsx       # Expandable source chunk preview & relevance score
```

---

## Getting Started

### Prerequisites

- **Python** `3.10+`
- **Node.js** `18+` and `npm`
- **OpenAI API Key** (for answer generation; embeddings and reranking run 100% locally)

### 1. Clone the Repository

```bash
git clone https://github.com/AshutoshYadav08/devdocs-ai.git
cd devdocs-ai
```

*(Note: If the `frontend/` directory is still on the feature branch prior to merging, run `git checkout feat/frontend` to run the full-stack UI and backend together.)*

### 2. Backend Setup

Create and activate a virtual environment, then install dependencies:

```bash
python -m venv backend/venv

# Windows (PowerShell)
backend\venv\Scripts\Activate.ps1

# macOS / Linux
source backend/venv/bin/activate

pip install -r requirements.txt
```

Configure your environment file:

```bash
# Windows (PowerShell)
Copy-Item backend/.env.example backend/.env

# macOS / Linux
cp backend/.env.example backend/.env
```

Add your OpenAI API key to `backend/.env`:

```env
OPENAI_API_KEY=sk-your-openai-api-key
```

Start the FastAPI server (must be launched from inside `backend/`):

```bash
cd backend
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

- **API Base URL:** `http://localhost:8000`
- **Interactive Swagger UI:** `http://localhost:8000/docs`

> On first launch, FastEmbed automatically downloads and caches the quantized ONNX embedding and cross-encoder models (~150 MB total).

### 3. Frontend Setup

Open a second terminal and start the Next.js development server:

```bash
cd frontend
npm install
npm run dev
```

- **Web App URL:** `http://localhost:3000`

---

## How to Use

### Via Web UI (`http://localhost:3000`)

1. **Upload Documentation:** Click **Upload Document** in the left sidebar and select any `.pdf`, `.docx`, `.md`, `.txt`, or `.csv` file. The backend extracts, cleans, chunks, embeds, and indexes it into Qdrant immediately.
2. **Ask Questions:** Type a technical question into the chat input.
3. **Inspect Citations:** Expand the **Source Cards** beneath any assistant response to verify the exact file name, chunk ID, raw passage text, and relevance score used to construct the answer.
4. **Test Hallucination Guardrails:** Ask an unrelated question (e.g., *"What is the capital of Mars?"*). The abstention gate short-circuits before calling OpenAI and replies: `"I don't have enough information in the provided documentation."`
5. **Manage Knowledge Base:** Click the trash icon next to any document in the sidebar to delete both the raw file on disk and all associated vector points in Qdrant.

### Via REST API

**Upload a document:**
```bash
curl -X POST "http://localhost:8000/documents/" \
  -F "file=@/path/to/architecture.pdf"
```

**List indexed documents:**
```bash
curl "http://localhost:8000/documents/"
```

**Query your documentation:**
```bash
curl -X POST "http://localhost:8000/query/" \
  -H "Content-Type: application/json" \
  -d '{"question": "How does the retrieval pipeline prevent hallucinations?"}'
```

**Example JSON response:**
```json
{
  "answer": "DevDocs AI checks both the peak semantic similarity score and the cross-encoder reranker score via has_sufficient_context(). If either score falls below its configured threshold, the API abstains without calling the LLM.",
  "sources": [
    {
      "source": "DevDocs AI RAG Implementation Progress.pdf",
      "chunk_id": 4,
      "score": 0.7812,
      "text": "..."
    }
  ]
}
```

**Delete a document:**
```bash
curl -X DELETE "http://localhost:8000/documents/architecture.pdf"
```

### Via CLI & Evaluation Suite

> **Note:** Qdrant's local persistent storage holds an exclusive file lock per process. Stop the running FastAPI `uvicorn` server before running standalone CLI scripts against `backend/db/qdrant`.

From inside `backend/`:

```bash
# Batch-ingest documents from backend/data/documents/
python main.py ingest

# Interactive terminal Q&A loop
python main.py query

# Compare Semantic vs. Hybrid (BM25 + RRF) Hit@1, Hit@3, Hit@5, and MRR
python main.py evaluate

# Evaluate Cross-Encoder Reranked retrieval metrics
python evaluate_reranker.py

# Run Abstention & Hallucination confusion-matrix evaluation
python evaluate_abstention.py

# Sweep and calibrate confidence thresholds
python tune_threshold.py
```

---

## Configuration & Hyperparameters

Tunable retrieval parameters live in `backend/app_core/config.py`:

| Parameter | Default | Description |
| :--- | :---: | :--- |
| `EMBEDDING_DIMENSION` | `384` | Vector size for `BAAI/bge-small-en-v1.5` |
| `COLLECTION_NAME` | `"devdocs"` | Persistent Qdrant collection name |
| `CHUNK_SIZE` | `300` | Target character budget per sentence-aligned chunk |
| `RETRIEVAL_CANDIDATE_K` | `20` | Stage-1 bi-encoder candidate pool size fetched from Qdrant |
| `TOP_K` | `5` | Stage-2 final passages retained after Cross-Encoder reranking |
| `CONTEXT_SCORE_MARGIN` | `2.0` | Maximum allowed reranker logit drop from top chunk |
| `CONFIDENCE_THRESHOLD` | `0.4` | Minimum top semantic cosine similarity required to answer |
| `RERANKER_CONFIDENCE_THRESHOLD` | `-5.0` | Minimum top Cross-Encoder logit score required to answer |

---

## Engineering Trade-offs & Roadmap

### Key Observations & Trade-offs
- **Two-Stage Reranking vs. Weighted RRF:** During evaluation on small-to-medium technical corpora, dense retrieval paired with a Cross-Encoder reranker (`Xenova/ms-marco-MiniLM-L-6-v2`) produced sharper top-1 ranking and cleaner abstention calibration than static BM25 + semantic RRF weights, while RRF remains valuable for exact error-code or symbol lookups.
- **Embedded Local Qdrant vs. Server Mode:** Running Qdrant in embedded disk mode (`path="db/qdrant"`) gives zero-Docker local onboarding, with the trade-off of single-process file locking. Switching `QdrantClient(url=...)` upgrades seamlessly to a containerized Qdrant server for multi-worker concurrency.
- **Sentence-Aware Character Chunking:** Lightweight and dependency-free, though markdown-header-aware or token-aware chunking with configurable overlap improves boundary continuity on long tables and code blocks.

### Future Enhancements
- [ ] Token- and Markdown-AST-aware chunking with configurable overlap.
- [ ] Server-Sent Events (SSE) token streaming from FastAPI to the Next.js chat UI.
- [ ] Hybrid candidate generation (Dense + BM25 RRF feeding into the Cross-Encoder reranker).
- [ ] Docker Compose setup (`backend` + `frontend` + `qdrant` service container) for one-command deployment.
- [ ] Multi-turn conversational query rewriting and chat history persistence.

---

## Additional Documentation

- **[architecture.md](architecture.md)** — End-to-end visual flowcharts for ingestion and query execution.
- **[QnA.md](QnA.md)** — 50 in-depth architectural and theoretical Q&As covering every design decision in DevDocs AI.
