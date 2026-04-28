from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class GenerateRecord(Base):
  __tablename__ = "generate_records"

  id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
  topic: Mapped[str] = mapped_column(String(255), nullable=False)
  requirements: Mapped[str | None] = mapped_column(LONGTEXT, nullable=True)
  promptText: Mapped[str | None] = mapped_column(LONGTEXT, nullable=True)
  referenceChunkIds: Mapped[str | None] = mapped_column(LONGTEXT, nullable=True)
  resultText: Mapped[str | None] = mapped_column(LONGTEXT, nullable=True)
  status: Mapped[str] = mapped_column(String(50), nullable=False, default="pending")
  errorMessage: Mapped[str | None] = mapped_column(LONGTEXT, nullable=True)
  createdAt: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
  updatedAt: Mapped[datetime] = mapped_column(
    DateTime,
    nullable=False,
    server_default=func.now(),
    onupdate=func.now(),
  )

  generatePapers: Mapped[list["GeneratePaper"]] = relationship(
    back_populates="record",
    cascade="all, delete-orphan",
    order_by="GeneratePaper.version",
  )


class GeneratePaper(Base):
  __tablename__ = "generate_papers"

  id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
  recordId: Mapped[int] = mapped_column(ForeignKey("generate_records.id"), nullable=False, index=True)
  title: Mapped[str] = mapped_column(String(255), nullable=False)
  content: Mapped[str] = mapped_column(LONGTEXT, nullable=False)
  version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
  createdAt: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())

  record: Mapped[GenerateRecord] = relationship(back_populates="generatePapers")
