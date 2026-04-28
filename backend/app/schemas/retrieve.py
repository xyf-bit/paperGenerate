from pydantic import BaseModel, Field


class RetrieveChunksRequest(BaseModel):
  topic: str
  paperIds: list[int] = Field(default_factory=list)
  limit: int = Field(default=5, ge=1, le=20)


class RetrieveChunkItem(BaseModel):
  paperId: int
  paperTitle: str
  chunkId: int
  chunkIndex: int
  content: str
  tokenCount: int
  score: int
  matchedTerms: list[str]


class RetrieveChunksData(BaseModel):
  topic: str
  keywords: list[str]
  total: int
  items: list[RetrieveChunkItem]


class RetrieveChunksResponse(BaseModel):
  code: int
  message: str
  data: RetrieveChunksData
