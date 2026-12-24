def build_sources(results):

    sources = []

    seen = set()

    for result in results:

        source = result.get(
            "source",
            "unknown"
        )

        chunk_id = result.get(
            "chunk_id",
            "unknown"
        )

        source_id = (
            f"{source}:{chunk_id}"
        )

        if source_id in seen:
            continue

        seen.add(source_id)

        sources.append({
            "source": source,
            "chunk_id": chunk_id
        })

    return sources


def build_response(
    answer,
    results
):

    sources = build_sources(
        results
    )

    return {
        "answer": answer,
        "sources": sources
    }