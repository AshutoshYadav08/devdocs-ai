def filter_context(
    results,
    score_margin=2.0
):
    """
    Keep results whose reranker score is
    within score_margin of the best result.
    """

    if not results:
        return []


    # ==========================================
    # Find strongest reranker score
    # ==========================================

    best_score = max(
        result.get(
            "rerank_score",
            float("-inf")
        )
        for result in results
    )


    # ==========================================
    # Calculate minimum acceptable score
    # ==========================================

    minimum_score = (
        best_score - score_margin
    )


    # ==========================================
    # Filter results
    # ==========================================

    filtered_results = [

        result

        for result in results

        if result.get(
            "rerank_score",
            float("-inf")
        ) >= minimum_score

    ]


    return filtered_results