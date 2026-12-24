def has_sufficient_context(
    results,
    min_semantic_score=0.75,
    min_rerank_score=5.0
):

    # ==========================================
    # No results
    # ==========================================

    if not results:
        return False


    # ==========================================
    # Best semantic score
    # ==========================================

    best_semantic_score = max(
        result.get("score", 0)
        for result in results
    )


    # ==========================================
    # Best reranker score
    # ==========================================

    best_rerank_score = max(
        result.get("rerank_score", float("-inf"))
        for result in results
    )


    # ==========================================
    # Semantic confidence
    # ==========================================

    semantic_ok = (
        best_semantic_score
        >= min_semantic_score
    )


    # ==========================================
    # Reranker confidence
    # ==========================================

    reranker_ok = (
        best_rerank_score
        >= min_rerank_score
    )


    # ==========================================
    # Final decision
    # ==========================================

    return (
        semantic_ok
        and reranker_ok
    )