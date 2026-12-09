from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

import numpy as np

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct
)

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "qdrant"
COLLECTION_NAME = "enterprise_e5_small"

class VectorStore:
    def __init__(self):
        DB_PATH.mkdir(
            parents=True,
            exist_ok=True
        )
        self.client = QdrantClient(
            path=str(DB_PATH)
        )
    # tạo collection chưa vector
    def create_collection(
        self,
        vector_size: int
    ):
        if self.client.collection_exists(
            COLLECTION_NAME
        ):
            self.client.delete_collection(
                COLLECTION_NAME
            )
        self.client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE
            )
        )
        print("Collection created successfully.")
        
    # lưu chunks, vector, metadata
    def add_documents(
        self,
        chunks: list[dict],
        embeddings: np.ndarray
    ):
        if len(chunks) != len(embeddings):
            raise ValueError(
                "Chunks and embeddings must have equal length."
            )
        points = []
        for chunk, vector in zip(
            chunks, embeddings
        ):
            point_id = str(
                uuid5(
                    NAMESPACE_URL,
                    chunk["chunk_id"]
                )
            )
            point = PointStruct(
                id=point_id,
                vector=vector.tolist(),
                payload=chunk
            )
            points.append(point)

        self.client.upsert(
            collection_name=COLLECTION_NAME,
            points=points,
            wait=True
        )
        print(f"Inserted {len(points)} points.")
        
    # tìm kiếm chunk tương đông câu hỏi
    def search(
        self,
        query_vector: np.ndarray,
        top_k: int = 5
    ) -> list[dict]:

        if not self.client.collection_exists(
            COLLECTION_NAME
        ):
            raise RuntimeError(
                "Collection not found. Run build_index.py first."
            )

        response = self.client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector.tolist(),
            limit=top_k,
            with_payload=True
        )
        results = []
        for hit in response.points:
            result = {
                **(hit.payload or {}),
                "score": hit.score
            }
            results.append(result)
        return results
    # đóng connect
    def close(self):
        self.client.close()
