import hashlib
import json
import os
import subprocess
import sys

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def fingerprint(root: Path) -> str:

    pdfs = sorted(
        (root / "data/raw").glob("*.pdf")
    )

    if not pdfs:
        raise RuntimeError(
            "No PDF files found in data/raw"
        )

    paths = pdfs + [
        root / "main.py",
        root / "build_index.py",
        root / "requirements.txt"
    ]

    paths += sorted(
        (root / "src").rglob("*.py")
    )

    digest = hashlib.sha256()

    for path in paths:

        relative_path = path.relative_to(root)

        digest.update(
            relative_path.as_posix().encode("utf-8")
            + b"\0"
        )

        with path.open("rb") as file:

            file_hash = hashlib.file_digest(
                file,
                "sha256"
            )

            digest.update(file_hash.digest())

    return digest.hexdigest()


def prepare_index(root: Path):

    data_dir = root / "data"

    marker = data_dir / ".index-fingerprint"

    chunks_path = (
        data_dir / "processed/chunks.json"
    )

    qdrant_path = data_dir / "qdrant"

    current_hash = fingerprint(root)

    # Reuse existing index
    if (
        marker.exists()
        and marker.read_text() == current_hash
        and chunks_path.exists()
        and qdrant_path.is_dir()
        and any(qdrant_path.iterdir())
    ):

        print("Reusing existing vector index")

        return

    print("Building vector index...")

    marker.unlink(missing_ok=True)

    chunks_path.unlink(missing_ok=True)

    # Document processing
    subprocess.run(
        [sys.executable, "main.py"],
        cwd=root,
        check=True
    )

    if not chunks_path.exists():

        raise RuntimeError(
            "chunks.json was not created"
        )

    chunks = json.loads(
        chunks_path.read_text(encoding="utf-8")
    )

    if not isinstance(chunks, list) or not chunks:

        raise RuntimeError(
            "No valid chunks found"
        )

    # Generate embeddings and build Qdrant
    subprocess.run(
        [sys.executable, "build_index.py"],
        cwd=root,
        check=True
    )

    if (
        not qdrant_path.is_dir()
        or not any(qdrant_path.iterdir())
    ):

        raise RuntimeError(
            "Qdrant index was not created"
        )

    if fingerprint(root) != current_hash:

        raise RuntimeError(
            "Input changed during indexing"
        )

    marker.write_text(current_hash)

    print(
        f"Index created successfully: "
        f"{len(chunks)} chunks"
    )


def main():

    # Avoid modifying the Windows local index
    if (
        ROOT != Path("/app")
        or not Path("/.dockerenv").exists()
    ):

        raise SystemExit(
            "Run this module inside Docker"
        )

    prepare_index(ROOT)

    os.execv(
        sys.executable,
        [
            sys.executable,
            "-m",
            "uvicorn",
            "api.main:app",
            "--host",
            "0.0.0.0",
            "--port",
            "8000",
            "--workers",
            "1",
            "--no-access-log"
        ]
    )


if __name__ == "__main__":
    main()