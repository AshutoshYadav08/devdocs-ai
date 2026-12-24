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


    # ==========================================
    # First retrieve without restrictive threshold
    # ==========================================

    retrieval_results = []


    for item in evaluation_data:

        question = item["question"]

        results = retriever.retrieve(
            question,
            top_k=5,
            score_threshold=0.0
        )

        retrieval_results.append({
            "question": question,
            "answerable": item["answerable"],
            "results": results
        })


    # ==========================================
    # Thresholds to test
    # ==========================================

    thresholds = [
        0.50,
        0.55,
        0.60,
        0.65,
        0.70,
        0.75,
        0.80,
        0.85
    ]


    print(
        "\n"
        + "=" * 80
    )

    print(
        "CONFIDENCE THRESHOLD EVALUATION"
    )

    print(
        "=" * 80
    )


    print(
        "\nThreshold   TP   FN   TN   FP   Accuracy"
    )

    print(
        "-" * 55
    )


    # ==========================================
    # Evaluate every threshold
    # ==========================================

    for threshold in thresholds:

        true_positive = 0
        false_negative = 0

        true_negative = 0
        false_positive = 0


        for item in retrieval_results:

            answerable = item["answerable"]

            results = item["results"]


            # ==================================
            # Find best semantic score
            # ==================================

            if results:

                best_score = max(
                    result["score"]
                    for result in results
                )

            else:

                best_score = 0


            sufficient_context = (
                best_score >= threshold
            )


            # ==================================
            # Classification
            # ==================================

            if answerable:

                if sufficient_context:

                    true_positive += 1

                else:

                    false_negative += 1


            else:

                if sufficient_context:

                    false_positive += 1

                else:

                    true_negative += 1


        total = (
            true_positive
            + false_negative
            + true_negative
            + false_positive
        )


        accuracy = (
            true_positive
            + true_negative
        ) / total


        print(
            f"{threshold:<10.2f}"
            f"{true_positive:<5}"
            f"{false_negative:<5}"
            f"{true_negative:<5}"
            f"{false_positive:<5}"
            f"{accuracy:.3f}"
        )


finally:

    vector_store.close()