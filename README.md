# DevDocs AI

A retrieval-augmented question-answering (RAG) prototype for technical documentation. DevDocs AI ingests local text files, indexes their content in Qdrant, retrieves relevant passages, and uses an LLM to answer questions with document context.

> **Current scope:** This repository contains a Python command-line workflow. It currently ingests `.txt` files; it is not a hosted web application or HTTP API.

## How it works

### Ingestion

1. Read text documents from `backend/data/documents/`.
2. Clean blank lines and split the text into sentence-based chunks.
3. Generate 384-dimensional embeddings with FastEmbed using `BAAI/bge-small-en-v1.5`.
4. Store chunk text and metadata in a persistent local Qdrant collection.
5. Generate stable point IDs so re-ingesting a document replaces its previous chunks.

### Question answering

1. Embed the user's question.
2. Retrieve semantic candidates from Qdrant.
3. Retrieve keyword candidates using BM25.
4. Combine the ranked lists with weighted Reciprocal Rank Fusion (RRF).
5. Build a context containing the selected passages and their source metadata.
6. Send the context and question to OpenAI `gpt-4.1-mini`.
7. Print the answer and the retrieved source chunks. The prompt instructs the model to use only the supplied context and to say when the documentation does not contain the answer.

## Architecture

```mermaid
flowchart TD
    A[TXT documents] --> B[Document loader]
    B --> C[Sentence-aware chunker]
    C --> D[FastEmbed embeddings]
    D --> E[(Local Qdrant)]

    F[User question] --> G[Question embedding]
    G --> H[Semantic retrieval]
    E --> H
    E --> I[BM25 index]
    F --> I
    H --> J[Weighted RRF]
    I --> J
    J --> K[Context builder]
    K --> L[Grounded prompt]
    L --> M[OpenAI gpt-4.1-mini]
    M --> N[Answer + retrieved sources]
```

## Tech stack

| Area | Technology |
| --- | --- |
| Language | Python |
| Embeddings | FastEmbed, `BAAI/bge-small-en-v1.5` |
| Vector database | Qdrant local storage |
| Keyword retrieval | BM25 via `rank-bm25` |
| Retrieval fusion | Weighted Reciprocal Rank Fusion |
| Answer generation | OpenAI API, `gpt-4.1-mini` |

## Repository structure

```text
devdocs-ai/
├── requirements.txt
└── backend/
    ├── .env.example
    ├── data/
    │   └── documents/       # Sample technical documentation
    ├── bm25_retriever.py
    ├── chunker.py
    ├── config.py
    ├── context_builder.py
    ├── document_loader.py
    ├── embeddings.py
    ├── evaluate_metrics.py
    ├── evaluation_dataset.json
    ├── hybrid_retriever.py
    ├── id_generator.py
    ├── ingest.py
    ├── llm.py
    ├── main.py              # Command dispatcher
    ├── prompt.py
    ├── query.py
    ├── retriever.py         # Semantic-only baseline
    └── vector_store.py
```

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/AshutoshYadav08/devdocs-ai.git
cd devdocs-ai
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

Run this from the repository root:

```bash
pip install -r requirements.txt
```

### 4. Configure the OpenAI API key

From the repository root, copy the example environment file:

```bash
# macOS / Linux
cp backend/.env.example backend/.env

# Windows PowerShell
Copy-Item backend/.env.example backend/.env
```

Open `backend/.env` and set your key:

```env
OPENAI_API_KEY=your_openai_api_key
```

Keep this file private. Do not commit API keys.

### 5. Ingest the sample documents

```bash
cd backend
python main.py ingest
```

This reads every `.txt` file in `backend/data/documents/`, chunks and embeds its content, then stores the vectors in the local Qdrant database at `backend/db/qdrant/`.

### 6. Ask questions

```bash
python main.py query
```

Example questions based on the bundled sample documents:

- Which database is used by the Contest Compiler?
- How is authentication handled?
- What is Redis used for?
- Which service executes submitted code?

### 7. Evaluate retrieval

After ingestion, run:

```bash
python main.py evaluate
```

The evaluation compares the semantic-only retriever with the hybrid retriever using:

- **Hit@1** — whether a relevant source file appears first.
- **Hit@3** — whether a relevant source file appears in the first three results.
- **Hit@5** — whether a relevant source file appears in the first five results.
- **MRR** — mean reciprocal rank of the first relevant source.

The current evaluation set contains **six questions** with expected source-file labels. These metrics are a small, file-level experiment—not a broad benchmark or a guarantee of answer correctness. Add more representative questions and chunk-level relevance labels before drawing strong conclusions.

## Configuration

The main retrieval settings are in `backend/config.py`:

| Setting | Current value | Purpose |
| --- | ---: | --- |
| `EMBEDDING_DIMENSION` | `384` | Embedding vector size |
| `COLLECTION_NAME` | `devdocs` | Qdrant collection |
| `CHUNK_SIZE` | `300` | Approximate character limit used by the sentence-based chunker |
| `TOP_K` | `5` | Number of final passages returned |
| `SCORE_THRESHOLD` | `0.65` | Semantic-search score threshold |

The hybrid retriever currently uses a candidate pool of at least 20 results and RRF weights of 0.7 for semantic ranking and 0.3 for BM25 ranking.

## Current limitations

- Only plain-text `.txt` documents are supported by the document loader.
- Chunking is sentence-aware and character-based; it is not token-count-aware.
- Qdrant runs in local persistent mode, so the indexed collection is stored on the machine running the project.
- The evaluation corpus is small and labels relevance at the source-file level.
- The committed workflow is CLI-based; there is no frontend, hosted API, authentication layer, or production deployment configuration in this repository.

## Possible next steps

- Add PDF and Markdown document loaders.
- Introduce configurable chunk overlap and token-aware chunking.
- Expand the evaluation set and label relevant chunks, not only source files.
- Add automated unit tests for ingestion, retrieval, RRF fusion, and abstention behavior.
- Compare semantic, BM25, and hybrid retrieval on the same evaluation set.
- Add a reranker only after measuring whether it improves retrieval quality on the evaluation data.

---

Built as an exploration of document ingestion, vector search, hybrid retrieval, and grounded LLM question answering.
