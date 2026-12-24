import json

from embeddings import EmbeddingModel
from vector_store import VectorStore
from reranked_retriever import RerankedRetriever
from confidence import has_sufficient_context

from app_core.config import (
    EMBEDDING_DIMENSION,
    COLLECTION_NAME,
    SCORE_THRESHOLD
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
    # Counters
    # ==========================================

    true_positive = 0
    false_negative = 0

    true_negative = 0
    false_positive = 0


    # ==========================================
    # Evaluate
    # ==========================================

    for item in evaluation_data:

        question = item["question"]

        expected_answerable = item["answerable"]


        results = retriever.retrieve(

            question,

            top_k=5,

            score_threshold=SCORE_THRESHOLD
        )


        sufficient_context = has_sufficient_context(
            results,
            min_semantic_score=0.75,
            min_rerank_score=5.0
        )


        # ======================================
        # Expected answerable
        # ======================================

        if expected_answerable:

            if sufficient_context:

                true_positive += 1

                prediction = "ANSWER"

            else:

                false_negative += 1

                prediction = "ABSTAIN"


        # ======================================
        # Expected unanswerable
        # ======================================

        else:

            if sufficient_context:

                false_positive += 1

                prediction = "ANSWER"

            else:

                true_negative += 1

                prediction = "ABSTAIN"


        print(
            "\nQuestion:",
            question
        )

        print(
            "Expected:",
            "ANSWER" if expected_answerable
            else "ABSTAIN"
        )

        print(
            "Predicted:",
            prediction
        )

        if results:

            print(
                "Best semantic score:",
                round(
                    max(
                        r["score"]
                        for r in results
                    ),
                    4
                )
            )

        else:

            print(
                "Best semantic score: None"
            )


    # ==========================================
    # Calculate metrics
    # ==========================================

    total = len(
        evaluation_data
    )


    accuracy = (
        true_positive
        + true_negative
    ) / total


    print(
        "\n"
        + "=" * 60
    )

    print(
        "ABSTENTION EVALUATION"
    )

    print(
        "=" * 60
    )


    print(
        "True Positive :",
        true_positive
    )

    print(
        "False Negative:",
        false_negative
    )

    print(
        "True Negative :",
        true_negative
    )

    print(
        "False Positive:",
        false_positive
    )

    print(
        f"Accuracy      : {accuracy:.3f}"
    )


finally:

    vector_store.close()