from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)

def split_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 100
) -> list[str]:

    if chunk_size <= 0:
        raise ValueError("Invalid chunk_size")

    if not 0 <= overlap < chunk_size:
        raise ValueError("Invalid overlap")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        length_function=len,
        separators=[
            "\n\n",
            "\n",
            ". ",
            "; ",
            " ",
            ""
        ]
    )

    return splitter.split_text(text)


def split_documents(
    documents: list[dict],
    chunk_size: int = 500,
    overlap: int = 100
) -> list[dict]:
    """Split documents while preserving metadata."""
    all_chunks = []

    for doc in documents:
        chunks = split_text(
            doc["text"],
            chunk_size,
            overlap
        )

        for index, chunk in enumerate(chunks):
            all_chunks.append({
                "chunk_id": (
                    f"{doc['source']}_"
                    f"p{doc['page']}_"
                    f"c{index}"
                ),
                "source": doc["source"],
                "page": doc["page"],
                "text": chunk
            })

    return all_chunks
