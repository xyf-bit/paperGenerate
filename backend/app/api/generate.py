from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import getDbSession
from app.schemas.generate import (
  GenerateDetailResponse,
  GenerateHistoryResponse,
  GenerateModelOptionsResponse,
  GenerateRequest,
  GenerateResponse,
)
from app.services.generate_service import (
  createGenerateResult,
  getGenerateDetail,
  getGenerateHistory,
  getGenerateModelOptions,
)

router = APIRouter(prefix="/generate", tags=["generate"])


@router.get("/model-options", response_model=GenerateModelOptionsResponse)
def getModelOptions():
  return {
    "code": 0,
    "message": "success",
    "data": getGenerateModelOptions(),
  }


@router.get("", response_model=GenerateHistoryResponse)
def listGenerateHistory(db: Session = Depends(getDbSession)):
  return {
    "code": 0,
    "message": "success",
    "data": getGenerateHistory(db),
  }


@router.get("/{recordId}", response_model=GenerateDetailResponse)
def getGenerateRecord(recordId: int, db: Session = Depends(getDbSession)):
  return {
    "code": 0,
    "message": "success",
    "data": getGenerateDetail(recordId, db),
  }


@router.post("", response_model=GenerateResponse)
def generatePaper(payload: GenerateRequest, db: Session = Depends(getDbSession)):
  result = createGenerateResult(
    topic=payload.topic,
    requirements=payload.requirements,
    paperIds=payload.paperIds,
    limit=payload.limit,
    model=payload.model,
    baseUrl=payload.baseUrl,
    apiKey=payload.apiKey,
    temperature=payload.temperature,
    previewOnly=payload.previewOnly,
    db=db,
  )

  return {
    "code": 0,
    "message": "success",
    "data": result,
  }
