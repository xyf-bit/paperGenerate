from datetime import datetime

from pydantic import BaseModel


class PaperUploadData(BaseModel):
  paperId: int
  title: str
  parseStatus: str


class PaperUploadResponse(BaseModel):
  code: int
  message: str
  data: PaperUploadData


class PaperListItem(BaseModel):
  id: int
  title: str
  fileType: str
  parseStatus: str
  wordCount: int
  createdAt: datetime


class PaperListResponse(BaseModel):
  code: int
  message: str
  data: list[PaperListItem]


class PaperChunkItem(BaseModel):
  id: int
  chunkIndex: int
  content: str
  tokenCount: int
  keywords: str | None
  createdAt: datetime


class PaperDetailData(BaseModel):
  id: int
  title: str
  fileName: str
  fileType: str
  filePath: str
  contentText: str | None
  parseStatus: str
  parseError: str | None
  wordCount: int
  createdAt: datetime
  updatedAt: datetime
  chunks: list[PaperChunkItem]


class PaperDetailResponse(BaseModel):
  code: int
  message: str
  data: PaperDetailData


class PaperParseData(BaseModel):
  paperId: int
  parseStatus: str
  wordCount: int
  chunkCount: int


class PaperParseResponse(BaseModel):
  code: int
  message: str
  data: PaperParseData
