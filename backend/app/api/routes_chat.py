
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.vector_store import search_chunks
from app.services.rag import generate_answer

router = APIRouter()


class ChatRequest(BaseModel):
    question: str
    filename: str | None = None
    language: str = "English"


@router.post("/api/chat")
def chat(request: ChatRequest):

    question = request.question.strip()
    filename = request.filename
    language = request.language

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    if language not in ["English", "Telugu"]:
        raise HTTPException(
            status_code=400,
            detail="Please select English or Telugu."
        )

    try:
        # Search only the selected document
        results = search_chunks(
            question,
            top_k=4,
            filename=filename
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]

        if not documents:
            if language == "Telugu":
                answer = "క్షమించండి, ఎంచుకున్న డాక్యుమెంట్‌లో ఈ సమాచారం కనుగొనబడలేదు."
            else:
                answer = "Sorry, I couldn't find this information in the selected document."

            return {
                "answer": answer,
                "sources": []
            }

        context = "\n\n".join(documents)

        # Generate answer in selected language
        answer = generate_answer(
            question,
            context,
            language
        )

        sources = []

        for metadata in metadatas:
            source_name = metadata.get("filename")

            if source_name and source_name not in sources:
                sources.append(source_name)

        return {
            "answer": answer,
            "sources": sources
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
