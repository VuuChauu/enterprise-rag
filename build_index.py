
import json
from pathlib import Path

from src.embedding import EmbeddingModel
from src.vector_store import VectorStore


BASE_DIR = Path(__file__).resolve().parent

CHUNKS_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "chunks.json"
)


def main():

    print("=== Building Vector Index ===")

    if not CHUNKS_PATH.exists():
        print("chunks.json not found.")
        print("Run python main.py first.")
        return

    with CHUNKS_PATH.open(
        "r", encoding="utf-8"
    ) as file:

        chunks = json.load(file)

    if not chunks:
        print("No chunks found.")
        return

    print(f"Total chunks: {len(chunks)}")

    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    embedder = EmbeddingModel()

    embeddings = embedder.embed_documents(
        texts
    )

    print(f"Embedding shape: {embeddings.shape}")

    vector_store = VectorStore()

    try:

        vector_store.create_collection(
            vector_size=embeddings.shape[1]
        )

        vector_store.add_documents(
            chunks,
            embeddings
        )

    finally:
        vector_store.close()

    print("Index built successfully.")


if __name__ == "__main__":
    main()
