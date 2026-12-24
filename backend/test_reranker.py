from reranker import Reranker


reranker = Reranker()


query = "Which service executes submitted code?"


documents = [

    {
        "text": (
            "The frontend of Contest Compiler "
            "is built using Next.js and TypeScript."
        ),
        "source": "deployment.txt",
        "chunk_id": "0"
    },

    {
        "text": (
            "Judge0 is used as the code execution "
            "service. Judge0 compiles and executes "
            "submitted code in a sandboxed environment."
        ),
        "source": "judge0.txt",
        "chunk_id": "0"
    },

    {
        "text": (
            "The Contest Compiler uses PostgreSQL "
            "as its primary relational database."
        ),
        "source": "database.txt",
        "chunk_id": "0"
    }

]


results = reranker.rerank(
    query,
    documents,
    top_k=3
)


print(
    "\n========== RERANKER RESULTS =========="
)


for index, result in enumerate(
    results,
    start=1
):

    print(
        f"\n[{index}] "
        f"{result['source']}"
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