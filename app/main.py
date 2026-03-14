import os
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .schemas import IndexResponse, AskRequest, AskResponse, Citation
from .utils import ensure_dir, new_id, safe_filename
from .pdf_loader import extract_pages
from .chunking import chunk_pages
from .rag import index_chunks, answer_with_citations


app = FastAPI(title="PDF Chatbot with Citations")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/index", response_model=IndexResponse)
async def index_pdf(file: UploadFile = File(...)):
    # print("Nam", file)
    # if not file.filename.lower().endswith(".pdf"):
    #     raise HTTPException(status_code=400, detail="Please upload a .pdf file")

    ensure_dir(settings.UPLOAD_DIR)
    document_id = new_id("doc_")
    filename = safe_filename(file.filename)
    save_path = os.path.join(settings.UPLOAD_DIR, f"{document_id}__{filename}")

    content = await file.read()
    with open(save_path, "wb") as f:
        f.write(content)

    pages = extract_pages(save_path)
    chunks = chunk_pages(pages)
    if not chunks:
        raise HTTPException(status_code=400, detail="No extractable text found in the PDF")

    count = index_chunks(document_id=document_id, filename=filename, chunks=chunks)

    return IndexResponse(document_id=document_id, filename=filename, chunks_indexed=count)


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    result = answer_with_citations(req.question, req.document_id)

    citations = [Citation(**c) for c in result["citations"]]
    return AskResponse(answer=result["answer"], citations=citations)


