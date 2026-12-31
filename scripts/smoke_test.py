import argparse
import re

import httpx


def require(condition, message):

    if not condition:
        raise RuntimeError(message)


def cites_page_one(result, filename):

    return any(
        str(source.get("source", ""))
        .replace("\\", "/")
        .split("/")[-1]
        .lower() == filename

        and str(source.get("page")) == "1"

        for source in result.get("sources", [])
    )


def check_sample(client):

    response = client.post(
        "/chat",
        json={
            "question":
            "Một tín chỉ có giá bao nhiêu tiền?"
        }
    )

    response.raise_for_status()

    result = response.json()

    require(
        result.get("answerable") is True,
        "Question should be answerable"
    )

    numbers = re.findall(
        r"\d+(?:[.,\s]\d{3})*",
        result["answer"]
    )

    require(
        any(
            re.sub(r"\D", "", number) == "850000"
            for number in numbers
        ),
        "Incorrect tuition fee"
    )

    require(
        cites_page_one(result, "hoc_phi.pdf"),
        "Missing correct citation"
    )

    print("[OK] Q09: Correct tuition and citation")

    response = client.post(
        "/chat",
        json={
            "question":
            "Mật khẩu wifi của trường là gì?"
        }
    )

    response.raise_for_status()

    result = response.json()

    require(
        result.get("answerable") is False
        and result.get("sources") == [],
        "Incorrect refusal"
    )

    print("[OK] Q19: Correct refusal")


def check_q16(client):

    response = client.post(
        "/chat",
        json={
            "question":
            "Em cần đạt kết quả học tập thế nào "
            "để được nhận hỗ trợ khuyến khích học tập?"
        }
    )

    response.raise_for_status()

    result = response.json()

    answer = result["answer"].lower()

    require(
        result.get("answerable") is True,
        "Q16 should be answerable"
    )

    require(
        cites_page_one(result, "hoc_bong.pdf"),
        "Incorrect scholarship citation"
    )

    require(
        not re.search(r"(?<!\d)70\s*%", answer),
        "Q16 contains the previous 70% error"
    )

    patterns = {
        "GPA": r"(?<!\d)3[,.]20?(?!\d)",
        "Conduct score": r"(?<!\d)80(?!\d)",
        "Credits": r"(?<!\d)15\s*(tín chỉ|tc)",
        "Grade F": r"\bf\b"
    }

    for name, pattern in patterns.items():

        require(
            re.search(pattern, answer),
            f"Q16 is missing: {name}"
        )

    print("[OK] Q16: Expected terms and citation")

    print("Answer:", result["answer"])


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--sample",
        action="store_true"
    )

    parser.add_argument(
        "--q16",
        action="store_true"
    )

    args = parser.parse_args()

    with httpx.Client(
        base_url="http://127.0.0.1:8000",
        timeout=300
    ) as client:

        # Test API
        response = client.get("/health")

        response.raise_for_status()

        health = response.json()

        require(
            health["status"] == "ok",
            "API is not healthy"
        )

        require(
            health["total_chunks"] > 0,
            "Vector database is empty"
        )

        print("[OK] API health")

        # Test documents
        response = client.get("/documents")

        response.raise_for_status()

        documents = response.json()

        if isinstance(documents, dict):

            documents = documents.get(
                "documents",
                []
            )

        require(
            len(documents) > 0,
            "No documents found"
        )

        print("[OK] Documents")

        # Test frontend
        response = httpx.get(
            "http://127.0.0.1:8501/_stcore/health",
            timeout=15
        )

        response.raise_for_status()

        print("[OK] Frontend health")

        # Record metrics before tests
        before_response = client.get("/metrics")

        before_response.raise_for_status()

        before = before_response.json()

        # Test validation
        response = client.post(
            "/chat",
            json={"question": "   "}
        )

        require(
            response.status_code == 422,
            "Invalid question should return 422"
        )

        print("[OK] Request validation")

        if args.sample:

            check_sample(client)

        if args.q16:

            check_q16(client)

        # Test monitoring
        response = client.get("/metrics")

        response.raise_for_status()

        metrics = response.json()

        require(
            metrics["chat_4xx"] > before["chat_4xx"],
            "Monitoring did not record validation error"
        )

        print("[OK] Monitoring")

        print(metrics)

        print("\nALL SMOKE TESTS PASSED")


if __name__ == "__main__":
    main()