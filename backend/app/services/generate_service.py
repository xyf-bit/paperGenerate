import json

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.generate import GenerateRecord
from app.models.paper import Paper, PaperChunk
from app.services.llm_service import generateText, getModelOptions
from app.services.retrieve_service import retrieveRelevantChunks


def getGenerateModelOptions() -> list[dict]:
  return getModelOptions()


def getGenerateHistory(db: Session) -> list[dict]:
  statement = select(GenerateRecord).order_by(GenerateRecord.id.desc())
  records = list(db.scalars(statement).all())

  return [
    {
      "id": record.id,
      "topic": record.topic,
      "status": record.status,
      "hasResult": bool(record.resultText),
      "referenceCount": len(parseReferenceChunkIds(record.referenceChunkIds)),
      "createdAt": record.createdAt,
      "updatedAt": record.updatedAt,
    }
    for record in records
  ]


def getGenerateDetail(recordId: int, db: Session) -> dict:
  record = db.get(GenerateRecord, recordId)

  if record is None:
    raise HTTPException(status_code=404, detail="生成记录不存在")

  referenceChunkIds = parseReferenceChunkIds(record.referenceChunkIds)
  references = getReferenceChunksByIds(referenceChunkIds, db)

  return {
    "id": record.id,
    "topic": record.topic,
    "requirements": record.requirements,
    "status": record.status,
    "promptPreview": record.promptText,
    "resultText": record.resultText,
    "errorMessage": record.errorMessage,
    "referenceChunkIds": referenceChunkIds,
    "references": references,
    "createdAt": record.createdAt,
    "updatedAt": record.updatedAt,
  }


def createGenerateResult(
  topic: str,
  requirements: str | None,
  paperIds: list[int],
  limit: int,
  model: str,
  baseUrl: str,
  apiKey: str | None,
  temperature: float,
  previewOnly: bool,
  db: Session,
) -> dict:
  normalizedTopic = topic.strip()
  normalizedRequirements = requirements.strip() if requirements else None
  normalizedModel = model.strip()
  normalizedBaseUrl = baseUrl.strip().rstrip("/")
  retrieveResult = retrieveRelevantChunks(
    topic=normalizedTopic,
    paperIds=paperIds,
    limit=limit,
    db=db,
  )
  referenceItems = retrieveResult["items"]
  promptPreview = buildPromptPreview(
    topic=normalizedTopic,
    requirements=normalizedRequirements,
    referenceItems=referenceItems,
  )
  referenceChunkIds = [item["chunkId"] for item in referenceItems]

  record = GenerateRecord(
    topic=normalizedTopic,
    requirements=normalizedRequirements,
    promptText=promptPreview,
    referenceChunkIds=json.dumps(referenceChunkIds, ensure_ascii=False),
    status="pending",
  )

  db.add(record)
  db.commit()
  db.refresh(record)

  if previewOnly or not (apiKey or "").strip():
    record.status = "preview"
    db.commit()
    db.refresh(record)

    return buildGenerateResponse(
      record=record,
      model=normalizedModel,
      baseUrl=normalizedBaseUrl,
      referenceItems=referenceItems,
    )

  try:
    resultText = generateText(
      apiKey=apiKey,
      baseUrl=normalizedBaseUrl,
      model=normalizedModel,
      promptText=promptPreview,
      temperature=temperature,
    )
    record.status = "success"
    record.resultText = resultText
    record.errorMessage = None
    db.commit()
    db.refresh(record)
  except HTTPException as error:
    db.rollback()
    failedRecord = db.get(GenerateRecord, record.id)

    if failedRecord is not None:
      failedRecord.status = "failed"
      failedRecord.errorMessage = str(error.detail)
      db.commit()

    raise


  return buildGenerateResponse(
    record=record,
    model=normalizedModel,
    baseUrl=normalizedBaseUrl,
    referenceItems=referenceItems,
  )


def buildGenerateResponse(record: GenerateRecord, model: str, baseUrl: str, referenceItems: list[dict]) -> dict:
  return {
    "recordId": record.id,
    "status": record.status,
    "topic": record.topic,
    "model": model,
    "baseUrl": baseUrl,
    "requirements": record.requirements,
    "promptPreview": record.promptText,
    "resultText": record.resultText,
    "referenceCount": len(referenceItems),
    "references": [
      {
        "chunkId": item["chunkId"],
        "paperId": item["paperId"],
        "paperTitle": item["paperTitle"],
        "chunkIndex": item["chunkIndex"],
        "score": item["score"],
        "content": item["content"],
      }
      for item in referenceItems
    ],
    "createdAt": record.createdAt,
  }


def parseReferenceChunkIds(referenceChunkIds: str | None) -> list[int]:
  if not referenceChunkIds:
    return []

  try:
    parsedIds = json.loads(referenceChunkIds)
  except json.JSONDecodeError:
    return []

  if not isinstance(parsedIds, list):
    return []

  result: list[int] = []

  for item in parsedIds:
    if isinstance(item, int):
      result.append(item)

  return result


def getReferenceChunksByIds(referenceChunkIds: list[int], db: Session) -> list[dict]:
  if not referenceChunkIds:
    return []

  statement = (
    select(PaperChunk, Paper.title)
    .join(Paper, Paper.id == PaperChunk.paperId)
    .where(PaperChunk.id.in_(referenceChunkIds))
  )
  rows = db.execute(statement).all()
  chunkMap = {
    chunk.id: {
      "chunkId": chunk.id,
      "paperId": chunk.paperId,
      "paperTitle": paperTitle,
      "chunkIndex": chunk.chunkIndex,
      "score": 0,
      "content": chunk.content,
    }
    for chunk, paperTitle in rows
  }

  return [chunkMap[chunkId] for chunkId in referenceChunkIds if chunkId in chunkMap]


def buildPromptPreview(topic: str, requirements: str | None, referenceItems: list[dict]) -> str:
  promptSections = [
    "你是一名学术写作助手，请基于用户过往论文内容生成新的论文草稿。",
    f"论文主题：{topic}",
  ]

  if requirements:
    promptSections.append(f"写作要求：{requirements}")
  else:
    promptSections.append("写作要求：请使用正式、清晰、学术化的中文表达，输出论文草稿。")

  if referenceItems:
    promptSections.append("参考资料：")

    for index, item in enumerate(referenceItems, start=1):
      promptSections.append(
        f"[{index}] 论文《{item['paperTitle']}》第 {item['chunkIndex']} 段：{item['content']}"
      )
  else:
    promptSections.append("参考资料：当前没有检索到高相关历史论文片段，请仅根据主题和要求输出通用草稿。")

  promptSections.extend(
    [
      "输出要求：",
      "1. 输出中文论文草稿。",
      "2. 结构包含：标题、摘要、关键词、引言、正文、结论。",
      "3. 优先参考提供的历史论文片段，但不要逐字照抄。",
      "4. 如果参考资料不足，可以合理补全内容，但要保持学术表达风格。",
    ]
  )

  return "\n\n".join(promptSections)
