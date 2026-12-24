from confidence import has_sufficient_context


# ==========================================
# Answerable example
# ==========================================

answerable = [

    {
        "score": 0.8069,
        "rerank_score": 5.884
    }

]


print(
    "Answerable:",
    has_sufficient_context(
        answerable,
        min_semantic_score=0.75,
        min_rerank_score=5.0
    )
)


# ==========================================
# Unanswerable example
# ==========================================

unanswerable = [

    {
        "score": 0.7748,
        "rerank_score": -0.5868
    }

]


print(
    "Unanswerable:",
    has_sufficient_context(
        unanswerable,
        min_semantic_score=0.75,
        min_rerank_score=5.0
    )
)