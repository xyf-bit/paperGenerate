from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Paper(Base):
  __tablename__ = "papers"

  id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
  title: Mapped[str] = mapped_column(String(255), nullable=False)
  fileName: Mapped[str] = mapped_column(String(255), nullable=False)
  fileType: Mapped[str] = mapped_column(String(50), nullable=False)
  filePath: Mapped[str] = mapped_column(String(500), nullable=False)
  contentText: Mapped[str | None] = mapped_column(LONGTEXT, nullable=True)
  parseStatus: Mapped[str] = mapped_column(String(50), nullable=False, default="pending")
  parseError: Mapped[str | None] = mapped_column(Text, nullable=True)
  wordCount: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
  createdAt: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
  updatedAt: Mapped[datetime] = mapped_column(
    DateTime,
    nullable=False,
    server_default=func.now(),
    onupdate=func.now(),
  )

  chunks: Mapped[list["PaperChunk"]] = relationship(
    back_populates="paper",
    cascade="all, delete-orphan",
    order_by="PaperChunk.chunkIndex",
  )


class PaperChunk(Base):
  __tablename__ = "paper_chunks"

  id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
  paperId: Mapped[int] = mapped_column(ForeignKey("papers.id"), nullable=False, index=True)
  chunkIndex: Mapped[int] = mapped_column(Integer, nullable=False)
  content: Mapped[str] = mapped_column(Text, nullable=False)
  tokenCount: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
  keywords: Mapped[str | None] = mapped_column(String(500), nullable=True)
  createdAt: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())

  paper: Mapped[Paper] = relationship(back_populates="chunks")
