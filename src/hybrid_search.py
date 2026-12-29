from src.bm25_search import BM25Search

# Reciprocal Rank Fusion (RRF)
def reciprocal_rank_fusion(
    rankings: list[list[dict]],
    k: int = 60
) -> list[dict]:

    if k < 1:
        raise ValueError("RRF k must be positive")
    # Khởi tạo 2 dictionary
    # lưu tổng điểm RRF của từng chunk
    fused_scores = {}
    # luu nội dung và metadata từng chunks
    documents = {}

    for ranking in rankings:

        seen = set()

        for rank, document in enumerate(
            ranking, start=1
        ):

            chunk_id = document["chunk_id"]

            if chunk_id in seen:
                continue

            seen.add(chunk_id)

            if chunk_id not in documents:
                documents[chunk_id] = {}
                fused_scores[chunk_id] = 0.0

            documents[chunk_id].update(document)

            fused_scores[chunk_id] += 1 / (k + rank)

    ranked_ids = sorted(
        fused_scores,
        key=fused_scores.get,
        reverse=True
    )

    results = []

    for chunk_id in ranked_ids:

        score = fused_scores[chunk_id]

        results.append({
            **documents[chunk_id],
            "rrf_score": score,
            "score": score,
            "score_type": "rrf"
        })

    return results


class HybridSearch:

    def __init__(
        self,
        embedder,
        vector_store,
        mode: str = "hybrid",
        candidate_k: int = 15,
        rrf_k: int = 60
    ):

        if mode not in [
            "dense", "bm25", "hybrid", "rerank"
        ]:
            raise ValueError("Invalid retrieval mode")

        self.embedder = embedder
        self.vector_store = vector_store
        self.mode = mode
        self.candidate_k = candidate_k
        self.rrf_k = rrf_k

        self.bm25 = None
        self.reranker = None

        if mode != "dense":
            self.bm25 = BM25Search()

        if mode == "rerank":

            from src.reranker import Reranker

            self.reranker = Reranker()

    def dense_search(
        self,
        query: str,
        top_k: int
    ) -> list[dict]:

        query_vector = self.embedder.embed_query(
            query
        )

        results = self.vector_store.search(
            query_vector,
            top_k=top_k
        )

        return [
            {
                **result,
                "dense_score": result["score"],
                "score_type": "cosine"
            }
            for result in results
        ]

    def search(
        self,
        query: str,
        top_k: int = 5
    ) -> list[dict]:

        if not query.strip() or top_k <= 0:
            return []

        if self.mode == "dense":
            return self.dense_search(
                query, top_k
            )

        if self.mode == "bm25":
            return self.bm25.search(
                query, top_k
            )

        pool_size = max(
            self.candidate_k,
            top_k
        )

        dense_results = self.dense_search(
            query,
            top_k=pool_size
        )

        sparse_results = self.bm25.search(
            query,
            top_k=pool_size
        )

        fused_results = reciprocal_rank_fusion(
            [dense_results, sparse_results],
            k=self.rrf_k
        )

        if self.mode == "rerank":

            return self.reranker.rerank(
                query,
                fused_results[:pool_size],
                top_k=top_k
            )

        return fused_results[:top_k]


if __name__ == "__main__":

    dense = [
        {"chunk_id": "A"},
        {"chunk_id": "B"},
        {"chunk_id": "C"}
    ]

    sparse = [
        {"chunk_id": "C"},
        {"chunk_id": "A"},
        {"chunk_id": "D"}
    ]

    results = reciprocal_rank_fusion(
        [dense, sparse]
    )

    for result in results:
        print(
            result["chunk_id"],
            result["rrf_score"]
        )
