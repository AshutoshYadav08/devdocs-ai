from response_builder import build_sources


results = [

    {
        "source": "database.txt",
        "chunk_id": 0,
        "text": "PostgreSQL is used..."
    },

    {
        "source": "database.txt",
        "chunk_id": 0,
        "text": "PostgreSQL is used..."
    },

    {
        "source": "architecture.txt",
        "chunk_id": 1,
        "text": "Redis is used..."
    }

]


sources = build_sources(
    results
)


print(
    "\n========== SOURCES ==========\n"
)


for index, source in enumerate(
    sources,
    start=1
):

    print(
        f"[{index}] "
        f"{source['source']} "
        f"(chunk {source['chunk_id']})"
    )