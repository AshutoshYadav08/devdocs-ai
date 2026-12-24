from app_core.config import RETRIEVAL_CANDIDATE_K
from reranker import Reranker


class RerankedRetriever:

    def __init__(
        self,
        embedding_model,
        vector_store
    ):

        self.embedding_model = embedding_model
        self.vector_store = vector_store

        self.reranker = Reranker()


    def retrieve(
        self,
        query,
        top_k=5,
        score_threshold=0.65
    ):

        # ==========================================
        # 1. Generate query embedding
        # ==========================================

        query_embedding = (
            self.embedding_model
            .generate_embeddings([query])[0]
        )


        # ==========================================
        # 2. Retrieve candidate chunks
        # ==========================================

        candidate_k = RETRIEVAL_CANDIDATE_K

        semantic_results = (
            self.vector_store.search(
                query_embedding,
                limit=candidate_k,
                score_threshold=score_threshold
            )
        )


        # ==========================================
        # 3. Format candidates
        # ==========================================

        candidates = []

        seen = set()

        for result in semantic_results:

            metadata = result.payload["metadata"]

            source = metadata["source"]

            chunk_id = metadata["chunk_id"]

            document_id = f"{source}:{chunk_id}"

            if document_id in seen:
                continue

            seen.add(document_id)

            candidates.append({

                "text": result.payload["text"],

                "score": result.score,

                "source": source,

                "chunk_id": chunk_id

            })


        # ==========================================
        # 4. Rerank candidates
        # ==========================================

        reranked_results = (
            self.reranker.rerank(
                query,
                candidates,
                top_k=top_k
            )
        )


        # ==========================================
        # 5. Return results
        # ==========================================

        return reranked_results