
import argparse
import json
from pathlib import Path
from time import perf_counter

from src.embedding import EmbeddingModel
from src.vector_store import VectorStore
from src.hybrid_search import HybridSearch

from evaluate_retrieval import first_evidence_rank


BASE_DIR = Path(__file__).resolve().parent

TEST_PATH = (
    BASE_DIR / "evaluation" / "test_cases.json"
)


def evaluate(
    retriever,
    cases: list[dict],
    top_k: int
) -> dict:

    ranks = []
    latencies = []

    for case in cases:

        # Skip out-of-scope questions
        if case["expected_source"] is None:
            continue

        question = case["question"]

        start = perf_counter()

        results = retriever.search(
            question,
            top_k=top_k
        )

        elapsed = (
            perf_counter() - start
        ) * 1000

        rank = first_evidence_rank(
            case,
            results
        )

        ranks.append(rank)
        latencies.append(elapsed)

        status = (
            f"PASS: rank {rank}"
            if rank is not None
            else "MISS"
        )

        print(f"\n{case['id']} | {question}")
        print(f"{status} | {elapsed:.2f} ms")

        if rank is None:

            print(
                f"Expected: "
                f"{case['expected_source']} "
                f"page {case['expected_page']}"
            )

            for hit in results:

                print(
                    f"  {hit['source']} "
                    f"p.{hit['page']} "
                    f"| score={hit['score']:.4f}"
                )

    n = len(ranks)

    if n == 0:
        raise ValueError("No positive test cases")

    hit_at_1 = sum(
        rank == 1
        for rank in ranks
    ) / n

    hit_at_k = sum(
        rank is not None
        for rank in ranks
    ) / n

    mrr = sum(
        1 / rank if rank is not None else 0
        for rank in ranks
    ) / n

    mean_latency = sum(latencies) / n

    return {
        "positive_cases": n,
        "hit_at_1": hit_at_1,
        "hit_at_k": hit_at_k,
        "mrr": mrr,
        "mean_latency_ms": mean_latency
    }


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        choices=[
            "dense",
            "bm25",
            "hybrid",
            "rerank",
            "all"
        ],
        default="all"
    )

    parser.add_argument(
        "--top-k",
        type=int,
        default=5
    )

    parser.add_argument(
        "--candidate-k",
        type=int,
        default=15
    )

    args = parser.parse_args()

    if args.top_k < 1 or args.candidate_k < 1:
        parser.error("K must be positive")

    with TEST_PATH.open(
        "r", encoding="utf-8"
    ) as file:

        cases = json.load(file)

    positive_cases = [
        case for case in cases
        if case["expected_source"] is not None
    ]

    if not positive_cases:
        raise ValueError("No positive test cases")

    modes = (
        ["dense", "bm25", "hybrid", "rerank"]
        if args.mode == "all"
        else [args.mode]
    )

    embedder = EmbeddingModel()
    store = VectorStore()

    benchmark = {}

    try:

        for mode in modes:

            print("\n" + "=" * 60)
            print(f"EVALUATING MODE: {mode}")
            print("=" * 60)

            retriever = HybridSearch(
                embedder=embedder,
                vector_store=store,
                mode=mode,
                candidate_k=args.candidate_k
            )

            # Warm-up before measuring latency
            retriever.search(
                positive_cases[0]["question"],
                top_k=args.top_k
            )

            metrics = evaluate(
                retriever,
                cases,
                top_k=args.top_k
            )

            benchmark[mode] = metrics

            del retriever

    finally:
        store.close()

    print("\n=== BENCHMARK SUMMARY ===")

    print(
        f"{'Mode':<12}"
        f"{'Hit@1':>10}"
        f"{f'Hit@{args.top_k}':>10}"
        f"{'MRR':>10}"
        f"{'Latency':>14}"
    )

    for mode, metrics in benchmark.items():

        print(
            f"{mode:<12}"
            f"{metrics['hit_at_1']:>10.2%}"
            f"{metrics['hit_at_k']:>10.2%}"
            f"{metrics['mrr']:>10.4f}"
            f"{metrics['mean_latency_ms']:>11.2f} ms"
        )

    output_path = (
        BASE_DIR
        / "evaluation"
        / f"advanced_{args.mode}"
          f"_k{args.top_k}"
          f"_c{args.candidate_k}.json"
    )

    report = {
        "top_k": args.top_k,
        "candidate_k": args.candidate_k,
        "results": benchmark
    }

    with output_path.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            ensure_ascii=False,
            indent=2
        )

    print(f"\nResults saved to: {output_path}")


if __name__ == "__main__":
    main()
