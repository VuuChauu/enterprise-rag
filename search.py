
from src.embedding import EmbeddingModel
from src.vector_store import VectorStore


def main():

    print("=== Enterprise Semantic Search ===")

    embedder = EmbeddingModel()

    vector_store = VectorStore()

    try:

        while True:

            query = input(
                "\nEnter your question: "
            ).strip()

            if query.lower() in [
                "exit", "quit"
            ]:
                break

            if not query:
                continue

            query_vector = embedder.embed_query(
                query
            )

            results = vector_store.search(
                query_vector,
                top_k=5
            )

            print("\n=== Search Results ===")

            for index, result in enumerate(
                results, start=1
            ):

                print(f"\nResult {index}")

                print(
                    f"Score: {result['score']:.4f}"
                )

                print(
                    f"Source: {result['source']}"
                )

                print(
                    f"Page: {result['page']}"
                )

                print(
                    f"Text: {result['text']}"
                )

                print("-" * 60)

    finally:

        vector_store.close()

    print("Search session ended.")


if __name__ == "__main__":
    main()
