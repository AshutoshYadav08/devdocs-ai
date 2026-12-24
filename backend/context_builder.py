def build_context(
    results,
    max_characters=12000
):

    if not results:
        return ""


    context_parts = []

    current_length = 0


    for index, result in enumerate(
        results,
        start=1
    ):

        source = result.get(
            "source",
            "unknown"
        )

        chunk_id = result.get(
            "chunk_id",
            "unknown"
        )

        text = result.get(
            "text",
            ""
        ).strip()


        if not text:
            continue


        section = (

            f"[Document {index}]\n"
            f"Source: {source}\n"
            f"Chunk: {chunk_id}\n"
            f"Content:\n"
            f"{text}"

        )


        # ==================================
        # Context size protection
        # ==================================

        if (
            current_length
            + len(section)
            > max_characters
        ):

            break


        context_parts.append(
            section
        )

        current_length += len(section)


    return "\n\n".join(
        context_parts
    )