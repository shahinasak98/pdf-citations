import fitz  # pymupdf
from typing import List, Dict


def extract_pages(pdf_path: str) -> List[Dict]:
    """
    Returns: [{page: 1-based int, text: str}, ...]
    """
    doc = fitz.open(pdf_path)
    pages = []
    for i in range(len(doc)):
        page = doc.load_page(i)
        text = page.get_text("text") or ""
        pages.append({"page": i + 1, "text": text})
    doc.close()
    return pages