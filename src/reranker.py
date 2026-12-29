
from sentence_transformers import CrossEncoder


class Reranker:

    def __init__(
        self,
        model_name: str = (
            "cross-encoder/"
            "mmarco-mMiniLMv2-L12-H384-v1"
        )
    ):

        print(f"Loading reranker: {model_name}")

        self.model = CrossEncoder(
            model_name,
            max_length=512
        )

    def rerank(
        self,
        query: str,
        documents: list[dict],
        top_k: int = 5
    ) -> list[dict]:

        if not documents or top_k <= 0:
            return []

        pairs = [
            (query, document["text"])
            for document in documents
        ]

        scores = self.model.predict(
            pairs,
            batch_size=8,
            show_progress_bar=False,
            convert_to_numpy=True
        )

        ranked_documents = []

        for document, score in zip(
            documents, scores
        ):

            ranked_documents.append({
                **document,
                "rerank_score": float(score),
                "score": float(score),
                "score_type": "reranker"
            })

        ranked_documents.sort(
            key=lambda doc: doc["rerank_score"],
            reverse=True
        )

        return ranked_documents[:top_k]


if __name__ == "__main__":

    reranker = Reranker()

    query = "Điều kiện nhận học bổng là gì?"

    documents = [
        {
            "chunk_id": "A",
            "text": "Học phí là 850.000 đồng mỗi tín chỉ."
        },
        {
            "chunk_id": "B",
            "text": "Sinh viên có GPA từ 3,20 và điểm "
                    "rèn luyện từ 80 được xét học bổng."
        },
        {
            "chunk_id": "C",
            "text": "Sinh viên có thể mượn 5 cuốn sách."
        }
    ]

    results = reranker.rerank(
        query,
        documents,
        top_k=3
    )

    for i, result in enumerate(
        results, start=1
    ):

        print(f"\nRank {i}")
        print(f"Score: {result['score']:.4f}")
        print(result["text"])
