
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import uuid

from app.services.parser import extract_text
from app.services.chunker import split_text
from app.services.vector_store import add_chunks, get_uploaded_documents

router = APIRouter()

UPLOAD_DIR = Path("backend/data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_SIZE = 10 * 1024 * 1024


@router.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)):

    extension = Path(file.filename).suffix.lower()

    if extension not in [".pdf", ".txt"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are allowed."
        )

    content = await file.read()

    if len(content) > MAX_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File size must be below 10 MB."
        )

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    document_id = str(uuid.uuid4())
    filename = Path(file.filename).name
    saved_name = f"{document_id}_{filename}"
    file_path = UPLOAD_DIR / saved_name

    file_path.write_bytes(content)

    try:
        pages = extract_text(str(file_path))

        chunks = []

        for page in pages:
            page_chunks = split_text(page["text"])
            chunks.extend(page_chunks)

        if not chunks:
            raise ValueError("No readable text found in document.")

        chunks_indexed = add_chunks(chunks, saved_name)

        return {
            "document_id": document_id,
            "filename": filename,
            "chunks_indexed": chunks_indexed,
            "message": "Document uploaded successfully."
        }

    except Exception as error:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# Get uploaded documents
@router.get("/api/documents")
def list_documents():

    documents = get_uploaded_documents()

    return {
        "documents": documents
    }
