from bm25_retriever import BM25Retriever


class HybridRetriever:

    def __init__(
        self,
        embedding_model,
        vector_store
    ):

        self.embedding_model = embedding_model
        self.vector_store = vector_store

        # Load all indexed chunks once for the BM25 corpus.
        self.documents = self.vector_store.get_all_documents()
        self.bm25 = BM25Retriever(self.documents)

    def get_document_id(self, document):
        return f"{document['source']}:{document['chunk_id']}"

    def retrieve(
        self,
        query,
        top_k=5,
        score_threshold=0.65
    ):

        candidate_k = max(top_k * 4, 20)

        query_embedding = self.embedding_model.generate_embeddings(
            [query]
        )[0]

        semantic_results = self.vector_store.search(
            query_embedding,
            limit=candidate_k,
            score_threshold=score_threshold
        )

        formatted_semantic = []

        for result in semantic_results:
            formatted_semantic.append({
                "text": result.payload["text"],
                "score": result.score,
                "source": result.payload["metadata"]["source"],
                "chunk_id": result.payload["metadata"]["chunk_id"]
            })

        keyword_results = self.bm25.search(
            query,
            top_k=candidate_k
        )

        # Weighted Reciprocal Rank Fusion.
        scores = {}
        documents = {}

        rrf_constant = 60
        semantic_weight = 0.7
        keyword_weight = 0.3

        for rank, document in enumerate(formatted_semantic, start=1):
            doc_id = self.get_document_id(document)
            documents[doc_id] = document
            scores[doc_id] = (
                scores.get(doc_id, 0.0)
                + semantic_weight / (rrf_constant + rank)
            )

        for rank, document in enumerate(keyword_results, start=1):
            doc_id = self.get_document_id(document)
            documents[doc_id] = document
            scores[doc_id] = (
                scores.get(doc_id, 0.0)
                + keyword_weight / (rrf_constant + rank)
            )

        ranked_ids = sorted(
            scores,
            key=scores.get,
            reverse=True
        )

        final_results = []

        for doc_id in ranked_ids[:top_k]:
            document = documents[doc_id].copy()
            document["score"] = scores[doc_id]
            final_results.append(document)

        return self.remove_duplicates(final_results)

    @staticmethod
    def remove_duplicates(results):
        seen = set()
        unique_results = []

        for result in results:
            if result["text"] not in seen:
                seen.add(result["text"])
                unique_results.append(result)

        return unique_results
