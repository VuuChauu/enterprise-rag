from src.embedding import EmbeddingModel

embedding_model = EmbeddingModel()
# Giả sử đây là các chunks
texts = [
    "Nhân viên được nghỉ phép 12 ngày mỗi năm.",
    "Công ty làm việc từ thứ hai đến thứ sáu.",
    "Python là ngôn ngữ lập trình."
]

# Embedding tài liệu
document_vectors = embedding_model.embed_documents(texts)

# Câu hỏi người dùng
query = "Nhân viên có bao nhiêu ngày nghỉ phép?"

# Embedding câu hỏi
query_vector = embedding_model.embed_query(query)

print("Document shape:", document_vectors.shape)
print("Query shape:", query_vector.shape)

# Tính Cosine Similarity bằng tích vô hướng
# Vì các vector đã được chuẩn hóa
scores = document_vectors @ query_vector

print(scores)

# Tìm văn bản có điểm cao nhất
best_index = np.argmax(scores)

print("Best document:", texts[best_index])
print("Score:", scores[best_index])