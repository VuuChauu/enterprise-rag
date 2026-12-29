
import json
import re
import unicodedata
from pathlib import Path

from rank_bm25 import BM25Okapi


BASE_DIR = Path(__file__).resolve().parent.parent

CHUNKS_PATH = (
    BASE_DIR / "data" / "processed" / "chunks.json"
)


def tokenize(text: str) -> list[str]:

    text = unicodedata.normalize("NFC", text)
    text = text.casefold()

    return re.findall(r"\w+", text)


class BM25Search:

    def __init__(self):

        if not CHUNKS_PATH.exists():
            raise FileNotFoundError(
                "chunks.json not found. Run main.py first."
            )

        with CHUNKS_PATH.open(
            "r", encoding="utf-8"
        ) as file:
            self.chunks = json.load(file)

        self.tokenized_corpus = [
            tokenize(chunk["text"])
            for chunk in self.chunks
        ]

        if not any(self.tokenized_corpus):
            raise ValueError("Empty BM25 corpus")

        self.token_sets = [
            set(tokens)
            for tokens in self.tokenized_corpus
        ]

        self.bm25 = BM25Okapi(
            self.tokenized_corpus,
            k1=1.5,
            b=0.75
        )

        print(f"BM25 initialized: {len(self.chunks)} chunks")

    def search(
        self,
        query: str,
        top_k: int = 5
    ) -> list[dict]:

        query_tokens = tokenize(query)

        if not query_tokens or top_k <= 0:
            return []

        scores = self.bm25.get_scores(query_tokens)

        query_terms = set(query_tokens)

        matched_indices = []

        for i, terms in enumerate(self.token_sets):
            common_terms = query_terms.intersection(terms)
            if common_terms:
                matched_indices.append(i)

        ranked_indices = sorted(
            matched_indices,
            key=lambda i: scores[i],
            reverse=True
        )[:top_k]

        results = []

        for index in ranked_indices:

            score = float(scores[index])

            results.append({
                **self.chunks[index],
                "bm25_score": score,
                "score": score,
                "score_type": "bm25"
            })

        return results


if __name__ == "__main__":

    searcher = BM25Search()

    results = searcher.search(
        "Một tín chỉ bao nhiêu tiền?"
    )

    for i, result in enumerate(results, start=1):

        print(f"\nRank: {i}")
        print(f"BM25: {result['bm25_score']:.4f}")
        print(f"Source: {result['source']}")
        print(f"Page: {result['page']}")
        print(f"Text: {result['text']}")
