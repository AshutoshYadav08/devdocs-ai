from pathlib import Path
from document_loader import load_document
from chunker import chunk_text
from embeddings import EmbeddingModel
from vector_store import VectorStore
from id_generator import generate_chunk_id

from app_core.config import (
    EMBEDDING_DIMENSION,
    COLLECTION_NAME,
    CHUNK_SIZE
)

DOCUMENTS_DIR = Path("data/documents")

def ingest_document(file_path: str, vector_store: VectorStore, embedding_model: EmbeddingModel):
    path = Path(file_path)
    document_id = path.stem

    # Delete previous version
    vector_store.delete_document(document_id)

    # Load document
    document = load_document(str(path))

    # Chunk document
    chunks = chunk_text(
        document["text"],
        document["metadata"]["source"],
        document_id,
        chunk_size=CHUNK_SIZE
    )

    # Generate embeddings
    texts = [chunk["text"] for chunk in chunks]
    embeddings = embedding_model.generate_embeddings(texts)

    # Generate stable IDs
    point_ids = [
        generate_chunk_id(document_id, chunk["metadata"]["chunk_id"])
        for chunk in chunks
    ]

    # Store new version
    vector_store.add_documents(chunks, embeddings, point_ids)

    return {
        "document_id": document_id,
        "source": document["metadata"]["source"],
        "chunks_created": len(chunks)
    }

def delete_document(document_id: str, vector_store: VectorStore):
    # Delete from Qdrant
    vector_store.delete_document(document_id)
    
    # Delete from filesystem (matches any extension)
    files = list(DOCUMENTS_DIR.glob(f"{document_id}.*"))
    if files:
        for f in files:
            f.unlink()
            
def list_documents():
    if not DOCUMENTS_DIR.exists():
        return []
    # List all files, ignoring directories
    files = [f for f in DOCUMENTS_DIR.iterdir() if f.is_file()]
    return [{"id": f.stem, "name": f.name} for f in files]
