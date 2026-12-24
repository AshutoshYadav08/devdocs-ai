from embeddings import EmbeddingModel
from vector_store import VectorStore
from reranked_retriever import RerankedRetriever

from app_core.config import (
    EMBEDDING_DIMENSION,
    COLLECTION_NAME,
    TOP_K,
    SCORE_THRESHOLD
)


embedding_model = EmbeddingModel()

vector_store = VectorStore(
    collection_name=COLLECTION_NAME,
    vector_size=EMBEDDING_DIMENSION
)


try:

    retriever = RerankedRetriever(
        embedding_model,
        vector_store
    )


    question = input(
        "\nAsk a question: "
    ).strip()


    if not question:

        print(
            "\nPlease enter a question."
        )

    else:

        results = retriever.retrieve(
            question,
            top_k=TOP_K,
            score_threshold=SCORE_THRESHOLD
        )


        print(
            "\n========== RERANKED RESULTS =========="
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
                round(result["score"], 4)
            )

            print(
                "Rerank Score:",
                round(result["rerank_score"], 4)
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


finally:

    vector_store.close()