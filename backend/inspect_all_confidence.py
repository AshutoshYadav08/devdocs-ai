import json

from embeddings import EmbeddingModel
from vector_store import VectorStore
from reranked_retriever import RerankedRetriever

from app_core.config import (
    EMBEDDING_DIMENSION,
    COLLECTION_NAME
)


# ==========================================
# Load evaluation dataset
# ==========================================

with open(
    "evaluation_dataset.json",
    "r",
    encoding="utf-8"
) as file:

    evaluation_data = json.load(file)


# ==========================================
# Initialize
# ==========================================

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


    print(
        "\n"
        + "=" * 90
    )

    print(
        "ALL QUERY CONFIDENCE SCORES"
    )

    print(
        "=" * 90
    )


    for item in evaluation_data:

        question = item["question"]

        answerable = item["answerable"]


        results = retriever.retrieve(
            question,
            top_k=5,
            score_threshold=0.0
        )


        if not results:

            print(
                f"\n{question}"
            )

            print(
                "No results."
            )

            continue


        best_semantic = max(
            result["score"]
            for result in results
        )


        best_rerank = max(
            result["rerank_score"]
            for result in results
        )


        sorted_semantic = sorted(
            results,
            key=lambda x: x["score"],
            reverse=True
        )


        if len(sorted_semantic) >= 2:

            semantic_margin = (
                sorted_semantic[0]["score"]
                - sorted_semantic[1]["score"]
            )

        else:

            semantic_margin = (
                sorted_semantic[0]["score"]
            )


        print(
            "\n"
            + "-" * 90
        )


        print(
            "Question:",
            question
        )


        print(
            "Expected:",
            "ANSWERABLE"
            if answerable
            else "UNANSWERABLE"
        )


        print(
            "Best semantic:",
            round(
                best_semantic,
                4
            )
        )


        print(
            "Best rerank:",
            round(
                best_rerank,
                4
            )
        )


        print(
            "Semantic margin:",
            round(
                semantic_margin,
                4
            )
        )


finally:

    vector_store.close()