
from pydantic import BaseModel, ConfigDict, Field

# quy định dữ liệu mà client cần gửi
class ChatRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        # ko cho phép Client gửi những trường dữ liệu ngoài Schema đã định nghĩa
        extra="forbid"
    )
    # yêu cầu câu hỏi phải là chuỗi, có ít nhất một ký tự và tối đa 1000
    question: str = Field(
        min_length=1,
        max_length=1000,
        description="Câu hỏi của người dùng"
    )


class SourceResponse(BaseModel):

    id: int
    source: str
    page: int
    text: str
    score: float
    score_type: str


class ChatResponse(BaseModel):

    answerable: bool
    answer: str
    sources: list[SourceResponse]

    mode: str

    retrieval_ms: float
    latency_ms: float


class DocumentResponse(BaseModel):

    source: str
    pages: list[int]
    chunk_count: int
