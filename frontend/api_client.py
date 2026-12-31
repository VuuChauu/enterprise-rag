import os

import httpx


API_BASE_URL = os.getenv(
    "RAG_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


class APIError(RuntimeError):
    pass


def request(
    method: str,
    endpoint: str,
    payload=None,
    timeout: float = 15
):

    try:

        with httpx.Client(
            base_url=API_BASE_URL,
            timeout=timeout
        ) as client:

            response = client.request(
                method,
                endpoint,
                json=payload
            )

            response.raise_for_status()

            return response.json()

    except httpx.TimeoutException as error:

        raise APIError(
            "Hệ thống phản hồi quá lâu. "
            "Vui lòng thử lại."
        ) from error

    except httpx.HTTPStatusError as error:

        raise APIError(
            f"Máy chủ trả về lỗi "
            f"{error.response.status_code}."
        ) from error

    except httpx.RequestError as error:

        raise APIError(
            "Không thể kết nối đến máy chủ."
        ) from error

    except ValueError as error:

        raise APIError(
            "Phản hồi từ máy chủ không hợp lệ."
        ) from error


def get_health():

    return request(
        "GET",
        "/health"
    )


def get_documents():

    result = request(
        "GET",
        "/documents"
    )

    if isinstance(result, dict):

        return result.get("documents", [])

    return result


def ask_question(question: str):

    return request(
        "POST",
        "/chat",
        payload={
            "question": question
        },
        timeout=240
    )