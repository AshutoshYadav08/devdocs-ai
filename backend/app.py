from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app_core import state
from embeddings import EmbeddingModel
from vector_store import VectorStore
from reranked_retriever import RerankedRetriever
from llm import LLM

from app_core.config import (
    EMBEDDING_DIMENSION,
    COLLECTION_NAME
)

from routers import query, documents

@asynccontextmanager
async def lifespan(app: FastAPI):
    # STARTUP
    print("\n========== STARTING DEV DOCS AI ==========")
    
    state.embedding_model = EmbeddingModel()
    
    state.vector_store = VectorStore(
        collection_name=COLLECTION_NAME,
        vector_size=EMBEDDING_DIMENSION
    )
    
    state.retriever = RerankedRetriever(
        state.embedding_model,
        state.vector_store
    )
    
    state.llm = LLM()
    
    print("RAG components initialized successfully.")
    
    yield
    
    # SHUTDOWN
    print("\n========== SHUTTING DOWN DEV DOCS AI ==========")
    if state.vector_store is not None:
        state.vector_store.close()
    print("Qdrant connection closed.")

app = FastAPI(
    title="DevDocs AI",
    description="Documentation-based RAG API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all origins for dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(query.router)
app.include_router(documents.router)

@app.get("/")
def root():
    return {"message": "DevDocs AI API is running"}