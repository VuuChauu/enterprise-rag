
import argparse
import csv
import json

from pathlib import Path

from src.rag_pipeline import RAGPipeline
from evaluate_retrieval import first_evidence_rank


BASE_DIR = Path(__file__).resolve().parent
EVAL_DIR = BASE_DIR / "evaluation"


def evaluate_case(pipeline, case):

    expected_answerable = (
        case["expected_source"] is not None
    )

    row = {
        "id": case["id"],
        "question": case["question"],
        "expected_answer": case["expected_answer"],
        "expected_answerable": int(expected_answerable),
        "expected_source": case["expected_source"],
        "expected_page": case["expected_page"],
        "evidence": case["evidence"],
        "answer": "",
        "answerable": "",
        "sources": "",
        "retrieval_hit": "",
        "citation_hit": "",
        "refusal_correct": "",
        "retrieval_ms": "",
        "latency_ms": "",
        "answer_correct": "",
        "faithfulness": "",
        "relevancy": "",
        "citation_support": "",
        "status": "OK",
        "error": ""
    }

    try:

        result = pipeline.ask(case["question"])

        answerable = result["answerable"]
        contexts = result["retrieved_contexts"]
        sources = result["sources"]

        row["answer"] = result["answer"]
        row["answerable"] = int(answerable)

        row["sources"] = json.dumps(
            sources,
            ensure_ascii=False
        )

        row["retrieval_ms"] = round(
            result["retrieval_ms"], 2
        )

        row["latency_ms"] = round(
            result["latency_ms"], 2
        )

        if expected_answerable:

            row["retrieval_hit"] = int(
                first_evidence_rank(
                    case, contexts
                ) is not None
            )

            row["citation_hit"] = int(
                first_evidence_rank(
                    case, sources
                ) is not None
            )

            # False refusal: answer exists,
            # but the system refuses.
            if not answerable:
                row["answer_correct"] = 0

        else:

            row["refusal_correct"] = int(
                not answerable and not sources
            )

        print(f"Answer: {result['answer']}")
        print(f"Latency: {row['latency_ms']} ms")

        raw = {
            "case": case,
            "result": result
        }

    except Exception as error:

        row["status"] = "ERROR"
        row["error"] = str(error)

        raw = {
            "case": case,
            "error": str(error)
        }

        print(f"ERROR: {error}")

    return row, raw


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        choices=["dense", "bm25", "hybrid", "rerank"],
        default="rerank"
    )

    parser.add_argument(
        "--top-k", type=int, default=5
    )

    parser.add_argument(
        "--candidate-k", type=int, default=15
    )

    parser.add_argument(
        "--tag", default="v1"
    )

    args = parser.parse_args()

    if args.top_k < 1 or args.candidate_k < 1:
        parser.error("K must be positive")

    cases = json.loads(
        (EVAL_DIR / "test_cases.json").read_text(
            encoding="utf-8"
        )
    )

    if not cases:
        raise ValueError("Empty test dataset")

    filename = (
        f"rag_{args.mode}"
        f"_k{args.top_k}"
        f"_c{args.candidate_k}"
        f"_{args.tag}"
    )

    csv_path = EVAL_DIR / f"{filename}.csv"
    json_path = EVAL_DIR / f"{filename}.json"

    if csv_path.exists() or json_path.exists():
        raise FileExistsError(
            "Results already exist. Use another --tag."
        )

    pipeline = RAGPipeline(
        top_k=args.top_k,
        mode=args.mode,
        candidate_k=args.candidate_k
    )

    rows = []
    raw_results = []

    try:

        print("Warming up RAG pipeline...")
        pipeline.ask(cases[0]["question"])

        for index, case in enumerate(
            cases, start=1
        ):

            print("\n" + "=" * 60)
            print(f"Case {index}/{len(cases)}")
            print(case["question"])

            row, raw = evaluate_case(
                pipeline, case
            )

            rows.append(row)
            raw_results.append(raw)

    finally:
        pipeline.close()

    with csv_path.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )

        writer.writeheader()
        writer.writerows(rows)

    with json_path.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(
            {
                "mode": args.mode,
                "top_k": args.top_k,
                "candidate_k": args.candidate_k,
                "cases": raw_results
            },
            file,
            ensure_ascii=False,
            indent=2
        )

    print(f"\nCSV saved: {csv_path}")
    print(f"JSON saved: {json_path}")


if __name__ == "__main__":
    main()
