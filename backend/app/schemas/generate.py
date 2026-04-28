from datetime import datetime

from pydantic import BaseModel, Field


class GenerateModelOptionItem(BaseModel):
  provider: str
  label: str
  model: str
  baseUrl: str
  note: str


class GenerateModelOptionsResponse(BaseModel):
  code: int
  message: str
  data: list[GenerateModelOptionItem]


class GenerateRequest(BaseModel):
  topic: str
  requirements: str | None = None
  paperIds: list[int] = Field(default_factory=list)
  limit: int = Field(default=5, ge=1, le=10)
  model: str
  baseUrl: str
  apiKey: str | None = None
  temperature: float = Field(default=0.7, ge=0, le=2)
  previewOnly: bool = False


class GenerateReferenceChunkItem(BaseModel):
  chunkId: int
  paperId: int
  paperTitle: str
  chunkIndex: int
  score: int
  content: str


class GenerateData(BaseModel):
  recordId: int
  status: str
  topic: str
  model: str
  baseUrl: str
  requirements: str | None
  promptPreview: str
  resultText: str | None
  referenceCount: int
  references: list[GenerateReferenceChunkItem]
  createdAt: datetime


class GenerateResponse(BaseModel):
  code: int
  message: str
  data: GenerateData


class GenerateHistoryItem(BaseModel):
  id: int
  topic: str
  status: str
  hasResult: bool
  referenceCount: int
  createdAt: datetime
  updatedAt: datetime


class GenerateHistoryResponse(BaseModel):
  code: int
  message: str
  data: list[GenerateHistoryItem]


class GenerateDetailData(BaseModel):
  id: int
  topic: str
  requirements: str | None
  status: str
  promptPreview: str | None
  resultText: str | None
  errorMessage: str | None
  referenceChunkIds: list[int]
  references: list[GenerateReferenceChunkItem]
  createdAt: datetime
  updatedAt: datetime


class GenerateDetailResponse(BaseModel):
  code: int
  message: str
  data: GenerateDetailData
