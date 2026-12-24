from embeddings import EmbeddingModel
from vector_store import VectorStore
from reranked_retriever import RerankedRetriever
from context_builder import build_context
from context_filter import filter_context
from prompt import build_rag_prompt
from llm import LLM
from response_builder import build_response
from confidence import has_sufficient_context

from app_core.config import (
    EMBEDDING_DIMENSION,
    COLLECTION_NAME,
    TOP_K,
    SCORE_THRESHOLD,
    CONFIDENCE_THRESHOLD,
    RERANKER_CONFIDENCE_THRESHOLD,
    CONTEXT_SCORE_MARGIN
)


# ==========================================
# 1. Initialize embedding model
# ==========================================

embedding_model = EmbeddingModel()


# ==========================================
# 2. Connect to persistent Qdrant
# ==========================================

vector_store = VectorStore(
    collection_name=COLLECTION_NAME,
    vector_size=EMBEDDING_DIMENSION
)


try:

    # ======================================
    # 3. Create reranked retriever
    # ======================================

    retriever = RerankedRetriever(
        embedding_model,
        vector_store
    )


    # ======================================
    # 4. Create LLM
    # ======================================

    llm = LLM()


    # ======================================
    # 5. Ask question
    # ======================================

    question = input(
        "\nAsk a question: "
    ).strip()


    if not question:

        print(
            "\nPlease enter a question."
        )


    else:

        # ==================================
        # 6. Retrieve relevant chunks
        # ==================================

        results = retriever.retrieve(
            question,
            top_k=TOP_K,
            score_threshold=SCORE_THRESHOLD
        )


        # ==================================
        # 7. Confidence check
        # ==================================

        sufficient_context = (
            has_sufficient_context(
                results,
                min_semantic_score=(
                    CONFIDENCE_THRESHOLD
                ),
                min_rerank_score=(
                    RERANKER_CONFIDENCE_THRESHOLD
                )
            )
        )


        if not sufficient_context:

            print(
                "\nI don't have enough information "
                "in the provided documentation."
            )


        else:

            # ==================================
            # 8. Display retrieved chunks
            # ==================================

            print(
                "\n========== RETRIEVED CHUNKS =========="
            )


            for index, result in enumerate(
                results,
                start=1
            ):

                print(
                    "\n-----------------------------"
                )


                print(
                    f"Result: [{index}]"
                )


                print(
                    "Semantic Score:",
                    round(
                        result["score"],
                        4
                    )
                )


                print(
                    "Rerank Score:",
                    round(
                        result["rerank_score"],
                        4
                    )
                )


                print(
                    "Source:",
                    result["source"]
                )


                print(
                    "Chunk ID:",
                    result["chunk_id"]
                )


                print(
                    "\nText:"
                )


                print(
                    result["text"]
                )


            # ==================================
            # 9. Filter context
            # ==================================

            filtered_results = filter_context(
                results,
                score_margin=CONTEXT_SCORE_MARGIN
            )


            # ==================================
            # 10. Safety check after filtering
            # ==================================

            if not filtered_results:

                print(
                    "\nI don't have enough information "
                    "in the provided documentation."
                )


            else:

                # ==============================
                # 11. Display context selection
                # ==============================

                print(
                    "\n========== SELECTED CONTEXT =========="
                )


                for index, result in enumerate(
                    filtered_results,
                    start=1
                ):

                    print(
                        f"[{index}] "
                        f"{result['source']} "
                        f"(chunk {result['chunk_id']}, "
                        f"rerank="
                        f"{result['rerank_score']:.4f})"
                    )


                # ==============================
                # 12. Build structured context
                # ==============================

                context = build_context(
                    filtered_results
                )


                # ==============================
                # 13. Build grounded prompt
                # ==============================

                prompt = build_rag_prompt(
                    question,
                    context
                )


                # ==============================
                # 14. Generate answer
                # ==============================

                answer = llm.generate(
                    prompt
                )


                # ==============================
                # 15. Build response
                # ==============================

                response = build_response(
                    answer,
                    filtered_results
                )


                # ==============================
                # 16. Display answer
                # ==============================

                print(
                    "\n========== ANSWER =========="
                )


                print(
                    response["answer"]
                )


                # ==============================
                # 17. Display sources
                # ==============================

                print(
                    "\n========== SOURCES =========="
                )


                for index, source in enumerate(
                    response["sources"],
                    start=1
                ):

                    print(
                        f"[{index}] "
                        f"{source['source']} "
                        f"— chunk "
                        f"{source['chunk_id']}"
                    )


finally:

    # ==========================================
    # 18. Always close Qdrant
    # ==========================================

    vector_store.close()