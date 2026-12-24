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
        + "=" * 80
    )

    print(
        "CONFIDENCE DIAGNOSTICS"
    )

    print(
        "=" * 80
    )


    for item in evaluation_data:

        # Only inspect unanswerable questions
        if item["answerable"]:
            continue


        question = item["question"]


        results = retriever.retrieve(
            question,
            top_k=5,
            score_threshold=0.0
        )


        print(
            "\n"
            + "-" * 80
        )

        print(
            "QUESTION:"
        )

        print(
            question
        )


        if not results:

            print(
                "No results."
            )

            continue


        print(
            "\nRetrieved candidates:"
        )


        for rank, result in enumerate(
            results,
            start=1
        ):

            print(
                f"\nRank: {rank}"
            )

            print(
                "Source:",
                result["source"]
            )

            print(
                "Chunk:",
                result["chunk_id"]
            )

            print(
                "Semantic score:",
                round(
                    result["score"],
                    4
                )
            )

            print(
                "Rerank score:",
                round(
                    result["rerank_score"],
                    4
                )
            )

            print(
                "Text:",
                result["text"]
            )


finally:

    vector_store.close()