
import fitz
from pathlib import Path


def extract_text(file_path: str):
    path = Path(file_path)
    extension = path.suffix.lower()

    pages = []

    if extension == ".pdf":
        document = fitz.open(file_path)

        for page_number, page in enumerate(document, start=1):
            text = page.get_text()

            if text.strip():
                pages.append({
                    "page": page_number,
                    "text": text
                })

        document.close()

    elif extension == ".txt":
        text = path.read_text(encoding="utf-8")

        pages.append({
            "page": None,
            "text": text
        })

    else:
        raise ValueError("Only PDF and TXT files are supported.")

    return pages
