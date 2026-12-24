# DevDocs AI Application Flow

This document outlines the architecture and data flow of the DevDocs AI RAG (Retrieval-Augmented Generation) application.

## High-Level Architecture Diagram

```mermaid
graph TD
    subgraph Frontend [Next.js UI]
        UI[Web Browser]
        Chat[Chat Interface]
        Sidebar[Document Sidebar]
        UI <--> Chat
        UI <--> Sidebar
    end

    subgraph Backend [FastAPI Server]
        RouterDoc[POST /documents]
        RouterQuery[POST /query]
        
        DocService[Document Service]
        Loader[Text Extractors: PDF, DOCX, MD]
        Chunker[Text Chunker]
        
        Retriever[Reranked Retriever]
        EmbedModel[FastEmbed Bi-Encoder]
        Reranker[Cross-Encoder Reranker]
        
        PromptBuilder[Prompt Builder]
        LLM[OpenAI API Client]
    end

    subgraph Storage [Persistent Storage]
        Qdrant[(Qdrant Vector DB)]
        Disk[(Local Disk /documents)]
    end

    %% Ingestion Flow
    Sidebar -- "Upload File" --> RouterDoc
    RouterDoc -- "Save File" --> Disk
    RouterDoc -- "Process" --> DocService
    DocService --> Loader
    Loader --> Chunker
    Chunker -- "Generate Embeddings" --> EmbedModel
    EmbedModel -- "Upsert Vectors + Metadata" --> Qdrant

    %% Query Flow
    Chat -- "Ask Question" --> RouterQuery
    RouterQuery --> Retriever
    Retriever -- "1. Embed Query" --> EmbedModel
    EmbedModel -- "2. Semantic Search" --> Qdrant
    Qdrant -- "3. Top 20 Candidates" --> Retriever
    Retriever -- "4. Rerank Candidates" --> Reranker
    Reranker -- "5. Top 5 Results" --> Retriever
    
    Retriever -- "Check Confidence" --> PromptBuilder
    PromptBuilder -- "Formatted Context + Query" --> LLM
    LLM -- "Generated Answer" --> RouterQuery
    RouterQuery -- "JSON Response + Sources" --> Chat
```

## 1. Data Ingestion Flow (Document Upload)
When a user uploads a file through the UI, the following sequence occurs:

1. **Upload:** The frontend sends a `POST /documents/` request containing the file (e.g., `.pdf`, `.docx`, `.txt`).
2. **Storage:** FastAPI saves the raw file to the local disk inside the `data/documents/` folder.
3. **Extraction:** The `document_service.py` calls `document_loader.py`, which uses libraries like `pypdf` or `python-docx` to extract raw text.
4. **Preprocessing & Chunking:** The text is cleaned and split into overlapping chunks to fit inside the embedding model's context window.
5. **Embedding:** The chunks are passed to the **FastEmbed** Bi-Encoder (`MiniLM-L6-v2`) which runs locally on the CPU to generate 384-dimensional dense vectors.
6. **Vector Storage:** The vectors, along with payload metadata (like chunk ID and source filename), are upserted into the persistent **Qdrant** database.

## 2. RAG Query Flow (Question Answering)
When a user asks a question in the chat interface:

1. **Query Submission:** The frontend sends a `POST /query/` request with the user's question.
2. **Initial Retrieval (Bi-Encoder):** 
   - The question is embedded using the exact same FastEmbed model used during ingestion.
   - A cosine similarity search is executed against **Qdrant**, retrieving the Top 20 candidate chunks.
3. **Precision Reranking (Cross-Encoder):**
   - The Top 20 candidates are passed to a highly accurate Cross-Encoder reranker.
   - The reranker computes a contextual relationship score between the question and each chunk.
   - The list is sorted, and only the Top 5 chunks are kept.
4. **Confidence Check:**
   - The system checks if the highest semantic and reranker scores meet a minimum threshold. If the documents don't contain the answer, the pipeline short-circuits to prevent hallucinations.
5. **LLM Generation:**
   - The surviving chunks are formatted into a rigid prompt template alongside the user's question.
   - The prompt is sent to the **OpenAI LLM** (`gpt-4o-mini`).
   - The LLM reasons over the provided context and returns an answer.
6. **Response Delivery:** The backend responds to the UI with the text answer and the original metadata chunks (rendered as clickable Source Cards).
