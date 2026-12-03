
def split_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 100
) -> list[str]:
    """Split text using a sliding window."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if not 0 <= overlap < chunk_size:
        raise ValueError("Invalid overlap")

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end == len(text):
            break

        start += chunk_size - overlap

    return chunks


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
