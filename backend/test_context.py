from context_builder import build_context
from context_filter import filter_context

results = [

    {
        "source": "database.txt",
        "chunk_id": 0,
        "text": (
            "The Contest Compiler uses PostgreSQL "
            "as its primary relational database."
        )
    },

    {
        "source": "judge0.txt",
        "chunk_id": 0,
        "text": (
            "Judge0 is used as the code execution service."
        )
    }

]


filtered_results = filter_context(
    results,
    min_rerank_score=5.0
)

context = build_context(
    filtered_results
)


print(
    "\n========== GENERATED CONTEXT ==========\n"
)

print(context)