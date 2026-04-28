import re

from fastapi import HTTPException
from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.models.paper import Paper, PaperChunk

commonStopTerms = {
  "研究",
  "设计",
  "分析",
  "论文",
  "系统",
  "基于",
  "关于",
  "实现",
  "方法",
}


def retrieveRelevantChunks(topic: str, paperIds: list[int], limit: int, db: Session) -> dict:
  normalizedTopic = topic.strip()

  if not normalizedTopic:
    raise HTTPException(status_code=400, detail="检索主题不能为空")

  keywords = extractKeywords(normalizedTopic)
  statement = buildChunkQuery(paperIds)
  rows = db.execute(statement).all()

  scoredItems = []

  for chunk, paperTitle in rows:
    score, matchedTerms = calculateChunkScore(
      content=chunk.content,
      paperTitle=paperTitle,
      topic=normalizedTopic,
      keywords=keywords,
    )

    if score <= 0:
      continue

    scoredItems.append(
      {
        "paperId": chunk.paperId,
        "paperTitle": paperTitle,
        "chunkId": chunk.id,
        "chunkIndex": chunk.chunkIndex,
        "content": chunk.content,
        "tokenCount": chunk.tokenCount,
        "score": score,
        "matchedTerms": matchedTerms,
      }
    )

  scoredItems.sort(key=lambda item: (-item["score"], item["paperId"], item["chunkIndex"]))
  items = scoredItems[:limit]

  return {
    "topic": normalizedTopic,
    "keywords": keywords,
    "total": len(scoredItems),
    "items": items,
  }


def buildChunkQuery(paperIds: list[int]) -> Select:
  statement = (
    select(PaperChunk, Paper.title)
    .join(Paper, Paper.id == PaperChunk.paperId)
    .where(Paper.parseStatus == "success")
  )

  if paperIds:
    statement = statement.where(PaperChunk.paperId.in_(paperIds))

  return statement.order_by(PaperChunk.paperId.asc(), PaperChunk.chunkIndex.asc())


def extractKeywords(topic: str) -> list[str]:
  keywords: list[str] = []

  addKeyword(keywords, topic.strip())

  englishTerms = re.findall(r"[a-zA-Z0-9]{2,}", topic.lower())
  chineseSegments = re.findall(r"[\u4e00-\u9fff]{2,}", topic)

  for term in englishTerms:
    addKeyword(keywords, term)

  for segment in chineseSegments:
    addKeyword(keywords, segment)

    maxLength = min(4, len(segment))

    for currentLength in range(maxLength, 1, -1):
      for startIndex in range(0, len(segment) - currentLength + 1):
        addKeyword(keywords, segment[startIndex:startIndex + currentLength])

  return keywords[:20]


def addKeyword(keywords: list[str], term: str) -> None:
  normalizedTerm = term.strip().lower()

  if len(normalizedTerm) < 2:
    return

  if normalizedTerm in commonStopTerms:
    return

  if normalizedTerm not in keywords:
    keywords.append(normalizedTerm)


def calculateChunkScore(content: str, paperTitle: str, topic: str, keywords: list[str]) -> tuple[int, list[str]]:
  searchableText = f"{paperTitle}\n{content}".lower()
  score = 0
  matchedTerms: list[str] = []

  normalizedTopic = topic.lower()

  if normalizedTopic in searchableText:
    score += len(normalizedTopic) * 2
    matchedTerms.append(normalizedTopic)

  for keyword in keywords:
    occurrenceCount = searchableText.count(keyword)

    if occurrenceCount <= 0:
      continue

    score += occurrenceCount * len(keyword)

    if keyword not in matchedTerms:
      matchedTerms.append(keyword)

  return score, matchedTerms
