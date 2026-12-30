
import os
import httpx

# environment variable RAG_API_URL
API_BASE_URL = os.getenv(
    "RAG_API_URL",
    "http://127.0.0.1:8000"
)


class APIError(Exception):
    pass


class RAGAPIClient:

    def __init__(
        self,
        base_url: str = API_BASE_URL
    ):

        self.base_url = base_url.rstrip("/")

    def _request(
        self,
        method: str,
        endpoint: str,
        timeout=5.0,
        **kwargs
    ):

        url = f"{self.base_url}{endpoint}"

        try:

            response = httpx.request(
                method=method,
                url=url,
                timeout=timeout,
                **kwargs
            )

            response.raise_for_status()

            return response.json()

        except httpx.TimeoutException as error:

            raise APIError(
                "Hệ thống phản hồi quá lâu. "
                "Vui lòng thử lại."
            ) from error

        except httpx.HTTPStatusError as error:

            status_code = error.response.status_code

            messages = {
                422: "Câu hỏi không hợp lệ.",
                500: "Backend gặp lỗi nội bộ.",
                502: "Phản hồi từ RAG không hợp lệ.",
                503: "Dịch vụ LLM chưa sẵn sàng.",
                504: "LLM phản hồi quá thời gian chờ."
            }

            message = messages.get(
                status_code,
                "Backend không thể xử lý yêu cầu."
            )

            raise APIError(
                f"HTTP {status_code}: {message}"
            ) from error

        except httpx.RequestError as error:

            raise APIError(
                "Không thể kết nối Backend. "
                "Hãy kiểm tra FastAPI Server."
            ) from error

        except ValueError as error:

            raise APIError(
                "Backend trả về dữ liệu không hợp lệ."
            ) from error

    def get_health(self) -> dict:

        return self._request(
            method="GET",
            endpoint="/health"
        )

    def get_documents(self) -> list[dict]:

        return self._request(
            method="GET",
            endpoint="/documents"
        )

    def ask(self, question: str) -> dict:

        return self._request(
            method="POST",
            endpoint="/chat",
            json={"question": question},
            timeout=httpx.Timeout(
                240.0,
                connect=5.0
            )
        )


if __name__ == "__main__":

    client = RAGAPIClient()

    try:
        print(client.get_health())
        print(client.get_documents())

    except APIError as error:
        print(f"Error: {error}")
