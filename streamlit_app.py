
import streamlit as st

from frontend.api_client import (
    RAGAPIClient,
    APIError
)


st.set_page_config(
    page_title="Enterprise RAG Assistant",
    page_icon="📚",
    layout="wide"
)

client = RAGAPIClient()


if "messages" not in st.session_state:

    st.session_state.messages = []


def render_sidebar():

    with st.sidebar:

        st.title("Knowledge Base")

        if st.button("Làm mới kết nối"):
            st.rerun()

        if st.button("Cuộc trò chuyện mới"):

            st.session_state.messages = []
            st.rerun()

        st.divider()

        try:

            health = client.get_health()

            st.success("Backend đang hoạt động")

        except APIError as error:

            st.error(str(error))
            return False

        st.subheader("Thông tin hệ thống")

        st.write(
            f"Retrieval mode: **{health['mode']}**"
        )

        st.caption(
            f"Top K: {health['top_k']} | "
            f"Candidate K: {health['candidate_k']}"
        )

        col1, col2 = st.columns(2)

        col1.metric(
            "Documents",
            health["total_documents"]
        )

        col2.metric(
            "Chunks",
            health["total_chunks"]
        )

        st.divider()

        st.subheader("Tài liệu")

        try:

            documents = client.get_documents()

            for document in documents:

                with st.expander(
                    f"📄 {document['source']}"
                ):

                    st.write(
                        f"Số trang: "
                        f"{len(document['pages'])}"
                    )

                    st.write(
                        f"Số chunks: "
                        f"{document['chunk_count']}"
                    )

                    st.write(
                        "Trang đã xử lý:",
                        document["pages"]
                    )

        except APIError as error:

            st.warning(str(error))

        st.divider()

        st.caption(
            "Dữ liệu được cập nhật bằng "
            "document processing và build index."
        )

        return True


def render_message(message):

    with st.chat_message(message["role"]):

        if "error" in message:

            st.error(message["error"])
            return

        st.write(message["content"])

        if message["role"] == "assistant":

            if not message.get("answerable", True):

                st.caption(
                    "Không đủ bằng chứng trong "
                    "kho tài liệu."
                )

            sources = message.get("sources", [])

            if sources:

                st.markdown("**Nguồn trích dẫn**")

                for source in sources:

                    title = (
                        f"[{source['id']}] "
                        f"{source['source']} "
                        f"- Trang {source['page']}"
                    )

                    with st.expander(title):

                        st.write(source["text"])

                        st.caption(
                            f"Score ({source['score_type']}): "
                            f"{source['score']:.4f}"
                        )

            retrieval_ms = message.get(
                "retrieval_ms", 0
            )

            latency_ms = message.get(
                "latency_ms", 0
            )

            mode = message.get("mode", "")

            st.caption(
                f"Retrieval: {mode} | "
                f"Retrieval time: {retrieval_ms:.2f} ms | "
                f"RAG latency: {latency_ms / 1000:.2f} s"
            )


def main():

    backend_ready = render_sidebar()

    st.title("Enterprise AI Assistant")

    st.caption(
        "Hỏi đáp thông tin từ tài liệu tiếng Việt "
        "bằng Retrieval-Augmented Generation."
    )

    if not st.session_state.messages:

        st.info(
            "Bạn có thể hỏi về học phí, học bổng, "
            "đăng ký tín chỉ hoặc quy chế sinh viên."
        )

        st.caption(
            "Bộ tài liệu hiện tại sử dụng dữ liệu giả lập."
        )

    # Display previous messages
    for message in st.session_state.messages:

        render_message(message)

    # Receive a new question
    prompt = st.chat_input(
        "Nhập câu hỏi về tài liệu...",
        max_chars=1000,
        disabled=not backend_ready
    )

    if prompt is None:
        return

    question = prompt.strip()

    if not question:

        st.warning("Vui lòng nhập câu hỏi.")
        return

    # Save the user message
    user_message = {
        "role": "user",
        "content": question
    }

    st.session_state.messages.append(
        user_message
    )

    render_message(user_message)

    # Request answer from FastAPI
    try:

        with st.spinner("Đang truy xuất tài liệu..."):

            result = client.ask(question)

        assistant_message = {
            "role": "assistant",
            "content": result["answer"],
            "answerable": result["answerable"],
            "sources": result["sources"],
            "mode": result["mode"],
            "retrieval_ms": result["retrieval_ms"],
            "latency_ms": result["latency_ms"]
        }

    except APIError as error:

        assistant_message = {
            "role": "assistant",
            "error": str(error)
        }

    # Save the assistant message
    st.session_state.messages.append(
        assistant_message
    )

    st.rerun()


if __name__ == "__main__":
    main()
