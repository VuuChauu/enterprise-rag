"""Small retrieval benchmark for Enterprise RAG Phase 2."""
import argparse
import json
import re
import time
import unicodedata
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def normalize(text):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip().casefold()


def first_evidence_rank(case, results):
    """Rank of first chunk containing the expected evidence and correct citation."""
    for rank, result in enumerate(results, 1):
        if (result.get("source") == case["expected_source"]
                and result.get("page") == case["expected_page"]
                and normalize(case["evidence"]) in normalize(result.get("text", ""))):
            return rank
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()
    if args.top_k < 1:
        parser.error("--top-k must be positive")

    # Reuse the modules you already wrote in Phase 2.
    from src.embedding import EmbeddingModel
    from src.vector_store import VectorStore

    cases = json.loads((BASE_DIR / "evaluation/test_cases.json").read_text(encoding="utf-8"))
    embedder = EmbeddingModel()
    store = VectorStore()
    ranks, latencies = [], []
    try:
        for case in cases:
            start = time.perf_counter()
            vector = embedder.embed_query(case["question"])
            results = store.search(vector, top_k=args.top_k)
            elapsed = (time.perf_counter() - start) * 1000
            print(f"\n{case['id']} | {case['question']}")
            if case["expected_source"] is None:
                # Out-of-scope: observe retrieval; don't score it as a positive case.
                print("OUT OF SCOPE (diagnostic only)")
                if results:
                    hit = results[0]
                    print(f"Top hit: {hit['source']} p.{hit['page']} | score={hit['score']:.4f}")
                else:
                    print("No hits")
                continue
            rank = first_evidence_rank(case, results)
            ranks.append(rank)
            latencies.append(elapsed)
            print(f"Expected: {case['expected_source']} p.{case['expected_page']} | {case['evidence']}")
            print(f"{'PASS: rank ' + str(rank) if rank else 'MISS'} | {elapsed:.1f} ms")
            for i, hit in enumerate(results, 1):
                print(f"  {i}. {hit['source']} p.{hit['page']} | score={hit['score']:.4f}")
    finally:
        store.close()

    n = len(ranks)
    if not n:
        print("No positive cases.")
        return
    hits = sum(r is not None for r in ranks)
    top1 = sum(r == 1 for r in ranks)
    mrr = sum(1/r if r else 0 for r in ranks) / n
    print("\n=== RETRIEVAL EVALUATION ===")
    print(f"Positive cases: {n}")
    print(f"Hit@1: {top1}/{n} = {top1/n:.2%}")
    print(f"Hit@{args.top_k}: {hits}/{n} = {hits/n:.2%}")
    print(f"MRR@{args.top_k}: {mrr:.4f}")
    print(f"Mean query embedding + retrieval latency: {sum(latencies)/n:.1f} ms")
    print("Out-of-scope questions are not included in these metrics.")


if __name__ == "__main__":
    main()
