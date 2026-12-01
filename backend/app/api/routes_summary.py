
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.summary import generate_summary
from app.services.vector_store import collection

router = APIRouter()


class SummaryRequest(BaseModel):
    filename: str
    language: str = "English"


@router.post("/api/summary")
def create_summary(request: SummaryRequest):

    if not request.filename.strip():
        raise HTTPException(
            status_code=400,
            detail="Please select a document."
        )

    if request.language not in ["English", "Telugu"]:
        raise HTTPException(
            status_code=400,
            detail="Please select English or Telugu."
        )

    try:
        results = collection.get(
            where={"filename": request.filename},
            include=["documents"]
        )

        documents = results.get("documents") or []

        if not documents:
            raise HTTPException(
                status_code=404,
                detail="No content found for this document."
            )

        context = "\n\n".join(documents)

        summary = generate_summary(
            context,
            request.language
        )

        return {"summary": summary}

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
