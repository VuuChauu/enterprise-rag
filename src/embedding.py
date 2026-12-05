import numpy as np
from sentence_transformers import SentenceTransformer

class EmbeddingModel:
    # khởi tạo và tải embeding model
    def __init__(self, model_name: str = "intfloat/multilingual-e5-small"):
        self.model_name = model_name
        print(f"loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
    # chuyển nhiều chunks văn bản thành vector
    def embed_documents(self, texts: list[str]) -> np.ndarray:
        passages = []
        for text in texts:
            passages.append(f"passage: {text}")

        embeddings = self.model.encode(
            passages,
            batch_size=32,
            show_progress_bar=True,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        return embeddings
    # chuyển câu hỏi người dùng thành một vector
    def embed_query(self, query: str) -> np.ndarray:
        embedding = self.model.encode(
            f"query: {query}", 
            convert_to_numpy=True, 
            normalize_embeddings=True
        )
        return embedding

