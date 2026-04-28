from pathlib import Path

from docx import Document
from pypdf import PdfReader

textFileEncodings = ("utf-8", "utf-8-sig", "gbk")


class FileParseError(Exception):
  def __init__(self, message: str, statusCode: int = 400):
    super().__init__(message)
    self.message = message
    self.statusCode = statusCode


def extractTextByFileType(filePath: Path, fileType: str) -> str:
  normalizedFileType = fileType.strip().lower()

  if normalizedFileType == "txt":
    return readTextFile(filePath)

  if normalizedFileType == "docx":
    return readDocxFile(filePath)

  if normalizedFileType == "pdf":
    return readPdfFile(filePath)

  raise FileParseError("当前不支持解析该文件类型")


def readTextFile(filePath: Path) -> str:
  hasDecodedContent = False

  for encoding in textFileEncodings:
    try:
      contentText = filePath.read_text(encoding=encoding)
      hasDecodedContent = True

      if contentText.strip():
        return contentText
    except UnicodeDecodeError:
      continue
    except OSError as error:
      raise FileParseError(f"txt 文件解析失败: {error}", statusCode=500) from error

  if hasDecodedContent:
    raise FileParseError("txt 文件中未提取到有效文本")

  raise FileParseError("无法识别 txt 文件编码，请先转换为 utf-8 或 gbk")


def readDocxFile(filePath: Path) -> str:
  try:
    document = Document(filePath)
  except Exception as error:
    raise FileParseError(f"docx 文件解析失败: {error}", statusCode=500) from error

  paragraphs = [paragraph.text.strip() for paragraph in document.paragraphs if paragraph.text.strip()]

  if not paragraphs:
    raise FileParseError("docx 文件中未提取到有效文本")

  return "\n\n".join(paragraphs)


def readPdfFile(filePath: Path) -> str:
  try:
    reader = PdfReader(str(filePath))
  except Exception as error:
    raise FileParseError(f"pdf 文件解析失败: {error}", statusCode=500) from error

  pageTexts: list[str] = []

  try:
    for page in reader.pages:
      pageText = (page.extract_text() or "").strip()

      if pageText:
        pageTexts.append(pageText)
  except Exception as error:
    raise FileParseError(f"pdf 文件解析失败: {error}", statusCode=500) from error

  if not pageTexts:
    raise FileParseError("pdf 文件未提取到有效文本，当前仅支持文本型 PDF，不支持扫描版 PDF")

  return "\n\n".join(pageTexts)
