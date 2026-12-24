from fastembed.rerank.cross_encoder import TextCrossEncoder


class Reranker:

    def __init__(
        self,
        model_name="Xenova/ms-marco-MiniLM-L-6-v2"
    ):

        self.model = TextCrossEncoder(
            model_name=model_name
        )


    def rerank(
        self,
        query,
        documents,
        top_k=5
    ):

        if not documents:
            return []

        # ==========================================
        # Extract candidate document texts
        # ==========================================

        document_texts = [
            document["text"]
            for document in documents
        ]

        # ==========================================
        # Generate reranking scores
        # ==========================================

        scores = list(
            self.model.rerank(
                query,
                document_texts
            )
        )

        # ==========================================
        # Attach scores
        # ==========================================

        reranked_documents = []

        for document, score in zip(
            documents,
            scores
        ):

            result = document.copy()

            result["rerank_score"] = float(
                score
            )

            reranked_documents.append(
                result
            )

        # ==========================================
        # Sort by reranker score
        # ==========================================

        reranked_documents.sort(
            key=lambda x: x["rerank_score"],
            reverse=True
        )

        return reranked_documents[:top_k]