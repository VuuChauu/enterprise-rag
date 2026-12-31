import streamlit as st

from frontend.api_client import (
    APIError,
    get_health,
    get_documents,
    ask_question
)


# ==========================
# PAGE CONFIGURATION
# ==========================

st.set_page_config(
    page_title="Cổng tra cứu tài liệu",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================
# STYLES
# ==========================

st.markdown(
    """
    <style>

    .block-container {
        max-width: 1050px;
        padding-top: 3rem;
        padding-bottom: 3rem;
    }

    h1 {
        font-size: 2rem !important;
        font-weight: 650 !important;
        letter-spacing: -0.7px;
    }

    h2 {
        font-size: 1.35rem !important;
        font-weight: 600 !important;
    }

    h3 {
        font-size: 1rem !important;
        font-weight: 600 !important;
    }

    section[data-testid="stSidebar"] {
        border-right: 1px solid #DDE4E0;
    }

    div.stButton > button {
        border-radius: 5px;
    }

    div[data-testid="stForm"] {
        border-radius: 6px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================
# DOCUMENT TITLES
# ==========================

DOCUMENT_TITLES = {
    "hoc_bong.pdf":
        "Chính sách học bổng",

    "hoc_phi.pdf":
        "Quy định học phí",

    "quy_che_dao_tao.pdf":
        "Quy chế đào tạo",

    "quy_che_sinh_vien.pdf":
        "Quy chế sinh viên"
}


def get_filename(path):

    return str(path).replace(
        "\\", "/"
    ).split("/")[-1]


def get_document_title(source):

    filename = get_filename(source)

    return DOCUMENT_TITLES.get(
        filename,
        filename
    )


# ==========================
# SESSION STATE
# ==========================

if "history" not in st.session_state:

    st.session_state.history = []


if "selected_result" not in st.session_state:

    st.session_state.selected_result = None


# ==========================
# LOAD SYSTEM INFORMATION
# ==========================

@st.cache_data(
    ttl=30,
    show_spinner=False
)
def load_system_information():

    return (
        get_health(),
        get_documents()
    )


# ==========================
# SIDEBAR
# ==========================

with st.sidebar:

    st.subheader("Cổng thông tin học vụ")

    st.caption(
        "Hệ thống tra cứu tài liệu nội bộ"
    )

    st.divider()

    st.markdown("**Danh mục tài liệu**")

    try:

        health, documents = (
            load_system_information()
        )

        for document in documents:

            source = document.get(
                "source",
                ""
            )

            title = get_document_title(source)

            st.markdown(f"- {title}")

        st.caption(
            f"{len(documents)} tài liệu hiện có"
        )

    except APIError:

        st.caption(
            "Tạm thời chưa thể tải danh mục."
        )

    st.divider()

    st.markdown("**Tra cứu gần đây**")

    if not st.session_state.history:

        st.caption(
            "Chưa có lịch sử tra cứu."
        )

    for index, item in enumerate(
        st.session_state.history
    ):

        question = item["question"]

        label = (
            question[:45] + "..."
            if len(question) > 45
            else question
        )

        if st.button(
            label,
            key=f"history_{index}",
            use_container_width=True
        ):

            st.session_state.selected_result = (
                index
            )

    if st.session_state.history:

        if st.button(
            "Xóa lịch sử",
            use_container_width=True
        ):

            st.session_state.history = []

            st.session_state.selected_result = None

            st.rerun()


# ==========================
# MAIN CONTENT
# ==========================

st.title("Tra cứu thông tin")

st.caption(
    "Tìm kiếm quy định đào tạo, học phí, "
    "học bổng và các chính sách sinh viên."
)

st.write("")


# ==========================
# SEARCH FORM
# ==========================

with st.form(
    "search_form",
    clear_on_submit=False
):

    question = st.text_area(
        "Nội dung cần tra cứu",
        placeholder=(
            "Nhập câu hỏi của bạn tại đây..."
        ),
        height=100,
        max_chars=1000
    )

    submitted = st.form_submit_button(
        "Tra cứu",
        type="primary"
    )


# ==========================
# PROCESS QUESTION
# ==========================

if submitted:

    question = question.strip()

    if not question:

        st.warning(
            "Vui lòng nhập nội dung cần tra cứu."
        )

    else:

        try:

            with st.spinner(
                "Đang tra cứu tài liệu..."
            ):

                result = ask_question(question)

            st.session_state.history.insert(
                0,
                {
                    "question": question,
                    "result": result
                }
            )

            # Keep the 10 most recent searches
            st.session_state.history = (
                st.session_state.history[:10]
            )

            st.session_state.selected_result = 0

            st.rerun()

        except APIError as error:

            st.error(str(error))


# ==========================
# DISPLAY RESULT
# ==========================

selected = st.session_state.selected_result

if (
    selected is not None
    and selected < len(st.session_state.history)
):

    record = st.session_state.history[selected]

    result = record["result"]

    st.divider()

    st.subheader("Kết quả tra cứu")

    st.caption(record["question"])

    if result.get("answerable"):

        st.markdown(
            result.get("answer", "")
        )

    else:

        st.info(
            result.get(
                "answer",
                "Chưa tìm thấy thông tin phù hợp "
                "trong tài liệu hiện có."
            )
        )

    # ==========================
    # SOURCES
    # ==========================

    sources = result.get("sources", [])

    if sources:

        st.write("")

        st.subheader("Tài liệu tham khảo")

        for index, source in enumerate(
            sources,
            start=1
        ):

            filename = source.get(
                "source",
                ""
            )

            title = get_document_title(filename)

            page = source.get("page", "")

            source_id = source.get(
                "id",
                index
            )

            with st.expander(
                f"[{source_id}] "
                f"{title} · Trang {page}"
            ):

                st.caption(
                    get_filename(filename)
                )

                st.write(
                    source.get("text", "")
                )

    # ==========================
    # TECHNICAL INFORMATION
    # ==========================

    with st.expander("Thông tin kỹ thuật"):

        st.write(
            "Retrieval mode",
            result.get("mode", "rerank")
        )

        retrieval_ms = result.get(
            "retrieval_ms"
        )

        latency_ms = result.get(
            "latency_ms"
        )

        if retrieval_ms is not None:

            st.write(
                f"Retrieval latency: "
                f"{retrieval_ms:.2f} ms"
            )

        if latency_ms is not None:

            st.write(
                f"Response time: "
                f"{latency_ms / 1000:.2f} s"
            )


# ==========================
# EMPTY STATE
# ==========================

else:

    st.write("")

    st.markdown("**Nội dung thường được tra cứu**")

    st.markdown(
        """
        - Số tín chỉ được đăng ký trong một học kỳ.
        - Điều kiện xét học bổng khuyến khích học tập.
        - Thời hạn và quy định đóng học phí.
        - Quy định bảo lưu kết quả học tập.
        """
    )