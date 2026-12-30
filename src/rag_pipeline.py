from time import perf_counter
from src.hybrid_search import HybridSearch
from src.bm25_search import BM25Search
from src.embedding import EmbeddingModel
from src.vector_store import VectorStore
from src.prompt_builder import build_messages
from src.llm import LLMClient


class RAGPipeline:

    
    def __init__(
        self,
        top_k: int = 5,
        mode: str = "dense",
        candidate_k: int = 15
    ):

        self.top_k = top_k

        self.embedder = EmbeddingModel()

        self.llm = LLMClient()

        self.vector_store = VectorStore()

        try:

            self.retriever = HybridSearch(
                embedder=self.embedder,
                vector_store=self.vector_store,
                mode=mode,
                candidate_k=candidate_k
            )

        except Exception:
            self.vector_store.close()
            raise


    def ask(self, question: str) -> dict:

        question = question.strip()

        if not question:
            raise ValueError("Question cannot be empty")

        start_time = perf_counter()

        # Retrieve relevant chunks
        contexts = self.retriever.search(
            question,
            top_k=self.top_k
        )

        retrieval_time = perf_counter()

        # Handle empty retrieval
        if not contexts:
            return {
                "answerable": False,
                "answer": "Không tìm thấy tài liệu phù hợp.",
                "sources": [],
                "retrieved_contexts": [],
                "retrieval_ms": (
                    retrieval_time - start_time
                ) * 1000,
                "latency_ms": (
                    perf_counter() - start_time
                ) * 1000
            }

        # Build prompt
        messages = build_messages(
            question,
            contexts
        )

        # Step 5: Generate answer
        result = self.llm.generate(messages)

        answerable = result.get("answerable")
        answer = result.get("answer")
        citations = result.get("citations")

        # Step 6: Validate response structure
        if type(answerable) is not bool:
            raise ValueError("Invalid answerable field")

        if not isinstance(answer, str):
            raise ValueError("Invalid answer field")

        if not isinstance(citations, list):
            raise ValueError("Invalid citations field")

        # Step 7: Handle insufficient evidence
        if not answerable:

            answer = (
                "Tôi không tìm thấy đủ thông tin "
                "trong tài liệu để trả lời câu hỏi này."
            )

            sources = []

        else:

            if not answer.strip() or not citations:
                raise ValueError(
                    "Answer must contain valid citations"
                )

            sources = []
            seen = set()

            # Step 8: Validate citation IDs
            for citation_id in citations:

                if (
                    type(citation_id) is not int
                    or not 1 <= citation_id <= len(contexts)
                ):
                    raise ValueError("Invalid citation ID")

                if citation_id in seen:
                    continue

                seen.add(citation_id)

                context = contexts[citation_id - 1]

                sources.append({
                    "id": citation_id,
                    "source": context["source"],
                    "page": context["page"],
                    "text": context["text"],
                    "score": context["score"],
                    "score_type": context.get("score_type", "cosine")
                })

        end_time = perf_counter()

        # Step 9: Return final response
        return {
            "answerable": answerable,
            "answer": answer,
            "sources": sources,
            "retrieved_contexts": contexts,
            "retrieval_ms": (
                retrieval_time - start_time
            ) * 1000,
            "latency_ms": (
                end_time - start_time
            ) * 1000
        }

    def close(self):
        self.vector_store.close()
