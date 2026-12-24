import json

from embeddings import EmbeddingModel
from vector_store import VectorStore
from reranked_retriever import RerankedRetriever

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


    hit_at_1 = 0
    hit_at_3 = 0
    hit_at_5 = 0

    reciprocal_rank_sum = 0


    # ==========================================
    # Evaluate
    # ==========================================

    for item in evaluation_data:

        question = item["question"]

        expected_sources = set(
            item["expected_sources"]
        )


        results = retriever.retrieve(

            question,

            top_k=5,

            score_threshold=SCORE_THRESHOLD
        )


        retrieved_sources = [

            result["source"]

            for result in results

        ]


        first_relevant_rank = None


        for rank, source in enumerate(
            retrieved_sources,
            start=1
        ):

            if source in expected_sources:

                first_relevant_rank = rank

                break


        # ==================================
        # Hit@1
        # ==================================

        if (
            first_relevant_rank is not None
            and first_relevant_rank <= 1
        ):

            hit_at_1 += 1


        # ==================================
        # Hit@3
        # ==================================

        if (
            first_relevant_rank is not None
            and first_relevant_rank <= 3
        ):

            hit_at_3 += 1


        # ==================================
        # Hit@5
        # ==================================

        if (
            first_relevant_rank is not None
            and first_relevant_rank <= 5
        ):

            hit_at_5 += 1


        # ==================================
        # MRR
        # ==================================

        if first_relevant_rank is not None:

            reciprocal_rank_sum += (
                1 / first_relevant_rank
            )


        # ==================================
        # Display
        # ==================================

        print(
            "\nQuery:",
            question
        )

        print(
            "Expected:",
            ", ".join(expected_sources)
        )

        print(
            "Retrieved:",
            ", ".join(retrieved_sources)
        )

        print(
            "First relevant rank:",
            first_relevant_rank
        )


    # ==========================================
    # Calculate metrics
    # ==========================================

    total = len(evaluation_data)


    hit_at_1_score = (
        hit_at_1 / total
    )

    hit_at_3_score = (
        hit_at_3 / total
    )

    hit_at_5_score = (
        hit_at_5 / total
    )

    mrr_score = (
        reciprocal_rank_sum / total
    )


    # ==========================================
    # Final result
    # ==========================================

    print(
        "\n\n"
        + "=" * 60
    )

    print(
        "RERANKED RETRIEVER METRICS"
    )

    print(
        "=" * 60
    )

    print(
        f"Hit@1 : {hit_at_1_score:.3f}"
    )

    print(
        f"Hit@3 : {hit_at_3_score:.3f}"
    )

    print(
        f"Hit@5 : {hit_at_5_score:.3f}"
    )

    print(
        f"MRR   : {mrr_score:.3f}"
    )


finally:

    vector_store.close()