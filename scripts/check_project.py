import argparse

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--ci",
        action="store_true"
    )

    args = parser.parse_args()

    required_files = [
        "main.py",
        "build_index.py",
        "requirements.txt",
        "src/llm.py",
        "src/vector_store.py",
        "src/rag_pipeline.py",
        "api/main.py",
        "api/schemas.py",
        "frontend/api_client.py",
        "streamlit_app.py"
    ]

    errors = []

    for filename in required_files:

        if not (ROOT / filename).is_file():

            errors.append(
                f"Missing file: {filename}"
            )

    environment_variables = [
        ("src/llm.py", "RAG_OLLAMA_URL"),
        ("frontend/api_client.py", "RAG_API_URL")
    ]

    for filename, variable in environment_variables:

        path = ROOT / filename

        if path.is_file():

            content = path.read_text(
                encoding="utf-8-sig"
            )

            if variable not in content:

                errors.append(
                    f"{filename} is missing {variable}"
                )

    if not args.ci:

        pdfs = list(
            (ROOT / "data/raw").glob("*.pdf")
        )

        if not pdfs:

            errors.append(
                "No PDF found in data/raw"
            )

    if errors:

        for error in errors:

            print(f"[FAIL] {error}")

        raise SystemExit(1)

    print("[OK] Project structure is valid")


if __name__ == "__main__":
    main()