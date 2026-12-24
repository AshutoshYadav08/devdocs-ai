from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from context_builder import build_context
from prompt import build_rag_prompt
from response_builder import build_response
from confidence import has_sufficient_context

from app_core.config import TOP_K, SCORE_THRESHOLD, CONFIDENCE_THRESHOLD, RERANKER_CONFIDENCE_THRESHOLD
from app_core import state

router = APIRouter(prefix="/query", tags=["query"])

class QueryRequest(BaseModel):
    question: str

@router.post("/")
def query_documents(request: QueryRequest):
    question = request.question.strip()

    if not question:
        return {"answer": "Please provide a question.", "sources": []}

    if state.retriever is None or state.llm is None:
        raise HTTPException(status_code=503, detail="Service not fully initialized")

    results = state.retriever.retrieve(
        question,
        top_k=TOP_K,
        score_threshold=SCORE_THRESHOLD
    )

    sufficient_context = has_sufficient_context(
        results,
        min_semantic_score=CONFIDENCE_THRESHOLD,
        min_rerank_score=RERANKER_CONFIDENCE_THRESHOLD
    )

    if not sufficient_context:
        return {
            "answer": "I don't have enough information in the provided documentation.",
            "sources": []
        }

    context = build_context(results)
    prompt = build_rag_prompt(question, context)
    answer = state.llm.generate(prompt)

    return build_response(answer, results)
