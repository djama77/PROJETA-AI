from datetime import datetime, timezone
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base

def utcnow():
    return datetime.now(timezone.utc)

class DiagnosticItem(Base):
    __tablename__ = "project_diagnostic_items"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(250), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    evidence: Mapped[str | None] = mapped_column(Text)
    source_document: Mapped[str | None] = mapped_column(String(500))
    source_locator: Mapped[str | None] = mapped_column(String(120))
    verification_status: Mapped[str] = mapped_column(String(30), nullable=False, default="to_verify")
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

class ProjectStakeholder(Base):
    __tablename__ = "project_stakeholders"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    stakeholder_type: Mapped[str] = mapped_column(String(80), nullable=False, default="institution")
    interest: Mapped[str | None] = mapped_column(Text)
    influence: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    expectations: Mapped[str | None] = mapped_column(Text)
    contribution: Mapped[str | None] = mapped_column(Text)
    position: Mapped[str] = mapped_column(String(30), nullable=False, default="neutral")
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

class ProjectNeed(Base):
    __tablename__ = "project_needs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    target_group: Mapped[str] = mapped_column(String(200), nullable=False)
    need: Mapped[str] = mapped_column(String(300), nullable=False)
    justification: Mapped[str | None] = mapped_column(Text)
    priority: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    evidence: Mapped[str | None] = mapped_column(Text)
    source_document: Mapped[str | None] = mapped_column(String(500))
    source_locator: Mapped[str | None] = mapped_column(String(120))
    verification_status: Mapped[str] = mapped_column(String(30), nullable=False, default="to_verify")
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
