from typing import List, Dict
from .config import settings


def chunk_pages(pages: List[Dict]) -> List[Dict]:
    """
    Input: [{page, text}]
    Output: [{page, chunk_text}]
    """
    size = settings.CHUNK_SIZE
    overlap = settings.CHUNK_OVERLAP

    chunks = []
    for p in pages:
        text = (p["text"] or "").strip()
        if not text:
            continue

        start = 0
        while start < len(text):
            end = min(start + size, len(text))
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append({"page": p["page"], "text": chunk_text})
            if end == len(text):
                break
            start = max(0, end - overlap)

    return chunks