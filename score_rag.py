import argparse
import csv

from pathlib import Path
from statistics import mean


def print_metric(name, rows, key):

    values = []

    for row in rows:

        value = row[key].strip()

        if value == "":
            continue

        if value not in ["0", "1"]:
            raise ValueError(
                f"Invalid score: {row['id']} - {key}"
            )

        values.append(int(value))

    if not values:

        print(f"{name}: Not evaluated")
        return

    passed = sum(values)
    total = len(values)

    print(
        f"{name:<28}: "
        f"{passed}/{total} = "
        f"{passed / total:.2%}"
        f" | reviewed {total}/{len(rows)}"
    )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "csv_file",
        type=Path
    )

    args = parser.parse_args()

    with args.csv_file.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:

        rows = list(csv.DictReader(file))

    completed = [
        row for row in rows
        if row["status"] == "OK"
    ]

    positives = [
        row for row in completed
        if row["expected_answerable"] == "1"
    ]

    negatives = [
        row for row in completed
        if row["expected_answerable"] == "0"
    ]

    answered = [
        row for row in completed
        if row["answerable"] == "1"
    ]

    errors = len(rows) - len(completed)

    print("\n=== RAG EVALUATION SUMMARY ===")

    print(f"Total cases: {len(rows)}")
    print(f"Completed: {len(completed)}")
    print(f"Errors: {errors}")
    print(f"Answerable cases: {len(positives)}")
    print(f"Out-of-scope cases: {len(negatives)}")

    print()

    print_metric(
        "Retrieval Hit Rate",
        positives,
        "retrieval_hit"
    )

    print_metric(
        "Citation Evidence Hit Rate",
        positives,
        "citation_hit"
    )

    print_metric(
        "Answer Correctness",
        positives,
        "answer_correct"
    )

    print_metric(
        "Faithfulness Pass Rate",
        answered,
        "faithfulness"
    )

    print_metric(
        "Answer Relevancy",
        answered,
        "relevancy"
    )

    print_metric(
        "Citation Support Rate",
        answered,
        "citation_support"
    )

    print_metric(
        "Correct Refusal Rate",
        negatives,
        "refusal_correct"
    )

    false_refusals = sum(
        row["answerable"] == "0"
        for row in positives
    )

    print(f"\nFalse refusals: {false_refusals}")

    latencies = [
        float(row["latency_ms"])
        for row in completed
        if row["latency_ms"]
    ]

    retrieval_times = [
        float(row["retrieval_ms"])
        for row in completed
        if row["retrieval_ms"]
    ]

    if retrieval_times:
        print(
            f"Mean Retrieval Latency: "
            f"{mean(retrieval_times):.2f} ms"
        )

    if latencies:
        print(
            f"Mean End-to-End Latency: "
            f"{mean(latencies):.2f} ms"
        )


if __name__ == "__main__":
    main()
