from typing import List, Dict, Optional
from groq import Groq
from .config import settings
from .vectorstore import get_collection
from .utils import read_text_snippet


client = Groq(api_key=settings.GROQ_API_KEY)


def index_chunks(document_id: str, filename: str, chunks: List[Dict]) -> int:
    """
    Store chunks with metadata: document_id, filename, page
    """
    collection = get_collection()

    ids = []
    docs = []
    metas = []

    for idx, ch in enumerate(chunks):
        chunk_id = f"{document_id}:{idx}"
        ids.append(chunk_id)
        docs.append(ch["text"])
        metas.append(
            {
                "document_id": document_id,
                "filename": filename,
                "page": int(ch["page"]),
                "chunk_index": idx,
            }
        )

    # Upsert: if re-indexing same doc_id, overwrite same ids
    print("my-check", ids, docs, metas)
    collection.upsert(ids=ids, documents=docs, metadatas=metas)
    return len(ids)


def retrieve(question: str, document_id: Optional[str], top_k: int) -> List[Dict]:
    collection = get_collection()

    where = {"document_id": document_id} if document_id else None
    res = collection.query(
        query_texts=[question],
        n_results=top_k,
        where=where,
        include=["documents", "metadatas", "distances"],
    )

    hits = []
    for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
        hits.append(
            {
                "text": doc,
                "meta": meta,
                "score": float(dist),
            }
        )
    return hits


def answer_with_citations(question: str, document_id: Optional[str]) -> Dict:
    hits = retrieve(question, document_id, settings.TOP_K)

    if not hits:
        return {
            "answer": "I couldn’t find anything relevant in the indexed PDFs yet. Please upload/index a PDF first.",
            "citations": [],
        }

    context_blocks = []
    for i, h in enumerate(hits, start=1):
        fn = h["meta"]["filename"]
        pg = h["meta"]["page"]
        cid = f'{h["meta"]["document_id"]}:{h["meta"]["chunk_index"]}'
        context_blocks.append(
            f"[Source {i} | {fn} | page {pg} | chunk {cid}]\n{h['text']}"
        )

    system = (
        "You are a helpful PDF QA assistant.\n"
        "Answer ONLY using the provided sources.\n"
        "If the answer is not in the sources, say you don't know.\n"
        "When you use sources, include citations like [1], [2] matching the source numbers.\n"
        "Do not invent page numbers or content."
    )
    prompt = (
        "Answer only from the provided PDF sources. "
        "If the answer is not present, say you do not know. "
        "Use inline citations like [1], [2].\n\n"
        f"Question: {question}\n\n"
        f"Sources:\n\n" + "\n\n".join(context_blocks)
    )
    resp = client.chat.completions.create(
    model=settings.GROQ_MODEL,
    messages=[
        {
            "role": "system",
            "content": system
        },
        {
            "role": "user",
            "content": prompt
        }
    ],
    temperature=0.2,
    )
    answer = resp.choices[0].message.content.strip()

    citations = []
    for i, h in enumerate(hits, start=1):
        meta = h["meta"]
        citations.append(
            {
                "filename": meta["filename"],
                "page": int(meta["page"]),
                "chunk_id": f'{meta["document_id"]}:{meta["chunk_index"]}',
                "snippet": read_text_snippet(h["text"], 320),
            }
        )

    return {"answer": answer, "citations": citations}