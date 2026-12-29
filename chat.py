import argparse
from ollama import ResponseError

from src.rag_pipeline import RAGPipeline


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode", 
        choices= ["dense", "bm25", "hybrid", "rerank"],
        default="dense"
    )
    args = parser.parse_args()
    print("=" * 60)
    print("Enterprise Knowledge Assistant")
    print("Powered by Qwen2.5 and Qdrant")
    print("Type 'exit' to quit")
    print("=" * 60)

    pipeline = RAGPipeline(top_k=5, mode=args.mode, candidate_k = 15)
    print(f"Retrieval mode: {args.mode} mode.")

    try:

        while True:

            question = input(
                "\nYou: "
            ).strip()

            if question.lower() in ["exit", "quit"]:
                break

            if not question:
                continue

            print("\nAI is thinking...")

            try:

                result = pipeline.ask(question)

            except (
                ConnectionError,
                ResponseError,
                ValueError,
                RuntimeError
            ) as error:

                print(f"Error: {error}")
                continue

            print("\nAI:")
            print(result["answer"])

            if result["sources"]:

                print("\nSources:")

                for source in result["sources"]:

                    print(
                        f"[{source['id']}] "
                        f"{source['source']} "
                        f"- Page {source['page']}"
                    )

                    print(
                        f"Score ({source['score_type']}): "
                        f"{source['score']:.4f}"
                    )

            print(
                f"\nLatency: "
                f"{result['latency_ms']:.2f} ms"
            )

            print("-" * 60)

    except KeyboardInterrupt:

        print("\nInterrupted.")

    finally:

        pipeline.close()

    print("Chat session ended.")


if __name__ == "__main__":
    main()
