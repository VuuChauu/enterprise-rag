import json
from pathlib import Path
from src.document_loader import load_documents
from src.text_splitter import split_documents
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "raw"
OUTPUT_PATH = (
    BASE_DIR / "data" / "processed" / "chunks.json"
)
def main():
    print("=== Enterprise RAG Pipeline ===")
    documents = load_documents(str(DATA_DIR))

    if not documents:
        print("khong tim thay pdf")
        return
    print(f"tong trang : {len(documents)}")

    chunks = split_documents(
        documents,
        chunk_size=500,
        overlap=100
    )
    print(f"tong chunks : {len(chunks)}")

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )
    with OUTPUT_PATH.open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(chunks, file, ensure_ascii=False, indent=2)
    print(f"Saved to: {OUTPUT_PATH}")
     # Step 4: Preview
    if chunks:
        print("\n=== First chunk ===")
        print(json.dumps(
            chunks[0],
            ensure_ascii=False,
            indent=2
        ))


if __name__ == "__main__":
    main()
