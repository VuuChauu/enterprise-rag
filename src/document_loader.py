from pathlib import Path
from pypdf import PdfReader
import re
# loai bo khoang trang
def clean_text(text: str)  -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()

# doc 1 file pdf
def load_pdf(file_path: Path) -> list[dict]:
    reader = PdfReader(file_path)
    documents = []
    for page_number, page in enumerate(
        reader.pages, start=1
    ):
        text = page.extract_text() or ""
        text = clean_text(text)

        if not text:
            print(f"Empty page {page_number} in {file_path.name}")
            continue

        documents.append({
            "source": file_path.name,
            "page": page_number,
            "text": text
        })
    return documents

# doc toan bo file pdf trong 1 thu muc
def load_documents(data_dir: str) -> list[dict]:
    documents = []
    for file_path in sorted(
        Path(data_dir).glob("*.pdf")
    ):
        print(f"Loading: {file_path.name}")
        documents.extend(load_pdf(file_path))
    return documents