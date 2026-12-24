from fastapi import APIRouter, UploadFile, File, HTTPException
import shutil
from pathlib import Path
from services.document_service import ingest_document, delete_document, list_documents, DOCUMENTS_DIR
from app_core import state

router = APIRouter(prefix="/documents", tags=["documents"])

@router.post("/")
async def upload_document(file: UploadFile = File(...)):
    allowed_extensions = (".txt", ".md", ".pdf", ".docx", ".csv")
    if not file.filename.lower().endswith(allowed_extensions):
        raise HTTPException(status_code=400, detail="Unsupported file format")
        
    DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
    file_path = DOCUMENTS_DIR / file.filename
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        result = ingest_document(str(file_path), state.vector_store, state.embedding_model)
        return {"message": "Document ingested successfully", "details": result}
    except Exception as e:
        # cleanup on failure
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/")
def get_documents():
    return {"documents": list_documents()}

@router.delete("/{document_id}")
def remove_document(document_id: str):
    try:
        delete_document(document_id, state.vector_store)
        return {"message": f"Document {document_id} deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
