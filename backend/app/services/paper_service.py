import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.models.paper import Paper, PaperChunk
from app.services.parser_service import FileParseError, extractTextByFileType

supportedFileTypes = {"pdf", "docx", "txt"}
chunkMaxLength = 500


def getPaperList(db: Session) -> list[Paper]:
  statement = select(Paper).order_by(Paper.id.desc())
  return list(db.scalars(statement).all())


def getPaperDetail(paperId: int, db: Session) -> Paper:
  statement = (
    select(Paper)
    .options(selectinload(Paper.chunks))
    .where(Paper.id == paperId)
  )
  paper = db.scalar(statement)

  if paper is None:
    raise HTTPException(status_code=404, detail="论文不存在")

  return paper


def parsePaper(paperId: int, db: Session) -> Paper:
  paper = getPaperDetail(paperId=paperId, db=db)

  absoluteFilePath = settings.baseDir / paper.filePath

  if not absoluteFilePath.exists():
    paper.parseStatus = "failed"
    paper.parseError = "论文原文件不存在"
    db.commit()
    db.refresh(paper)
    raise HTTPException(status_code=404, detail="论文原文件不存在")

  try:
    contentText = extractTextByFileType(filePath=absoluteFilePath, fileType=paper.fileType)
    paper.contentText = contentText
    paper.wordCount = countTextLength(contentText)
    paper.parseStatus = "success"
    paper.parseError = None
    syncPaperChunks(paper=paper, contentText=contentText)
    db.commit()
    db.refresh(paper)
    return paper
  except FileParseError as error:
    db.rollback()
    paper.parseStatus = "failed"
    paper.parseError = error.message
    db.commit()
    db.refresh(paper)
    raise HTTPException(status_code=error.statusCode, detail=error.message) from error
  except Exception as error:
    db.rollback()
    paper.parseStatus = "failed"
    paper.parseError = f"解析论文失败: {error}"
    db.commit()
    db.refresh(paper)
    raise HTTPException(status_code=500, detail=f"解析论文失败: {error}") from error


def countTextLength(contentText: str) -> int:
  return sum(1 for char in contentText if not char.isspace())


def syncPaperChunks(paper: Paper, contentText: str) -> None:
  paper.chunks.clear()

  for chunkIndex, chunkContent in enumerate(splitTextIntoChunks(contentText), start=1):
    paper.chunks.append(
      PaperChunk(
        chunkIndex=chunkIndex,
        content=chunkContent,
        tokenCount=countTextLength(chunkContent),
      )
    )


def splitTextIntoChunks(contentText: str) -> list[str]:
  normalizedText = contentText.replace("\r\n", "\n").strip()

  if not normalizedText:
    return []

  paragraphs = [paragraph.strip() for paragraph in normalizedText.split("\n\n") if paragraph.strip()]

  if not paragraphs:
    paragraphs = [normalizedText]

  chunks: list[str] = []
  currentChunk = ""

  for paragraph in paragraphs:
    paragraphParts = splitLongParagraph(paragraph)

    for part in paragraphParts:
      separator = "\n\n" if currentChunk else ""
      nextChunk = f"{currentChunk}{separator}{part}"

      if len(nextChunk) <= chunkMaxLength:
        currentChunk = nextChunk
      else:
        if currentChunk:
          chunks.append(currentChunk)
        currentChunk = part

  if currentChunk:
    chunks.append(currentChunk)

  return chunks


def splitLongParagraph(paragraph: str) -> list[str]:
  parts: list[str] = []
  remainingText = paragraph.strip()

  while remainingText:
    if len(remainingText) <= chunkMaxLength:
      parts.append(remainingText)
      break

    splitIndex = remainingText.rfind("。", 0, chunkMaxLength)

    if splitIndex == -1:
      splitIndex = remainingText.rfind("\n", 0, chunkMaxLength)

    if splitIndex == -1 or splitIndex < chunkMaxLength // 2:
      splitIndex = chunkMaxLength
    else:
      splitIndex += 1

    parts.append(remainingText[:splitIndex].strip())
    remainingText = remainingText[splitIndex:].strip()

  return [part for part in parts if part]


def saveUploadedPaper(file: UploadFile, db: Session) -> Paper:
  if not file.filename:
    raise HTTPException(status_code=400, detail="请选择要上传的论文文件")

  originalFileName = Path(file.filename).name
  fileExtension = Path(originalFileName).suffix.lower().lstrip(".")

  if fileExtension not in supportedFileTypes:
    raise HTTPException(status_code=400, detail="仅支持上传 pdf、docx、txt 文件")

  settings.paperUploadDir.mkdir(parents=True, exist_ok=True)

  storedFileName = f"{uuid4().hex}.{fileExtension}"
  storedFilePath = settings.paperUploadDir / storedFileName
  relativeFilePath = storedFilePath.relative_to(settings.baseDir).as_posix()

  try:
    with storedFilePath.open("wb") as outputFile:
      shutil.copyfileobj(file.file, outputFile)

    paper = Paper(
      title=Path(originalFileName).stem,
      fileName=originalFileName,
      fileType=fileExtension,
      filePath=relativeFilePath,
      parseStatus="pending",
      wordCount=0,
    )

    db.add(paper)
    db.commit()
    db.refresh(paper)
    return paper
  except Exception as error:
    db.rollback()

    if storedFilePath.exists():
      storedFilePath.unlink()

    raise HTTPException(status_code=500, detail=f"上传论文失败: {error}") from error
