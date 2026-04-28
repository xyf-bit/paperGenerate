from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.core.database import getDbSession
from app.schemas.paper import PaperDetailResponse, PaperListResponse, PaperParseResponse, PaperUploadResponse
from app.services.paper_service import getPaperDetail, getPaperList, parsePaper, saveUploadedPaper

router = APIRouter(prefix="/papers", tags=["papers"])


@router.get("", response_model=PaperListResponse)
def listPapers(db: Session = Depends(getDbSession)):
  papers = getPaperList(db)

  return {
    "code": 0,
    "message": "success",
    "data": [
      {
        "id": paper.id,
        "title": paper.title,
        "fileType": paper.fileType,
        "parseStatus": paper.parseStatus,
        "wordCount": paper.wordCount,
        "createdAt": paper.createdAt,
      }
      for paper in papers
    ],
  }


@router.get("/{paperId}", response_model=PaperDetailResponse)
def getPaper(paperId: int, db: Session = Depends(getDbSession)):
  paper = getPaperDetail(paperId=paperId, db=db)

  return {
    "code": 0,
    "message": "success",
    "data": {
      "id": paper.id,
      "title": paper.title,
      "fileName": paper.fileName,
      "fileType": paper.fileType,
      "filePath": paper.filePath,
      "contentText": paper.contentText,
      "parseStatus": paper.parseStatus,
      "parseError": paper.parseError,
      "wordCount": paper.wordCount,
      "createdAt": paper.createdAt,
      "updatedAt": paper.updatedAt,
      "chunks": [
        {
          "id": chunk.id,
          "chunkIndex": chunk.chunkIndex,
          "content": chunk.content,
          "tokenCount": chunk.tokenCount,
          "keywords": chunk.keywords,
          "createdAt": chunk.createdAt,
        }
        for chunk in paper.chunks
      ],
    },
  }


@router.post("/{paperId}/parse", response_model=PaperParseResponse)
def parsePaperById(paperId: int, db: Session = Depends(getDbSession)):
  paper = parsePaper(paperId=paperId, db=db)

  return {
    "code": 0,
    "message": "success",
    "data": {
      "paperId": paper.id,
      "parseStatus": paper.parseStatus,
      "wordCount": paper.wordCount,
      "chunkCount": len(paper.chunks),
    },
  }


@router.post("/upload", response_model=PaperUploadResponse)
async def uploadPaper(file: UploadFile = File(...), db: Session = Depends(getDbSession)):
  try:
    paper = saveUploadedPaper(file=file, db=db)
  finally:
    await file.close()

  return {
    "code": 0,
    "message": "success",
    "data": {
      "paperId": paper.id,
      "title": paper.title,
      "parseStatus": paper.parseStatus,
    },
  }
