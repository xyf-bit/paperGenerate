from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import getDbSession
from app.schemas.retrieve import RetrieveChunksRequest, RetrieveChunksResponse
from app.services.retrieve_service import retrieveRelevantChunks

router = APIRouter(prefix="/retrieve", tags=["retrieve"])


@router.post("/chunks", response_model=RetrieveChunksResponse)
def retrieveChunks(payload: RetrieveChunksRequest, db: Session = Depends(getDbSession)):
  result = retrieveRelevantChunks(
    topic=payload.topic,
    paperIds=payload.paperIds,
    limit=payload.limit,
    db=db,
  )

  return {
    "code": 0,
    "message": "success",
    "data": result,
  }
