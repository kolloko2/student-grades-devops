from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ControlType(str, Enum):
    exam = "exam"
    credit = "credit"
    diff_credit = "diff_credit"


class UserRole(str, Enum):
    teacher = "teacher"
    admin = "admin"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(200))
    role: Mapped[str] = mapped_column(String(20), default=UserRole.teacher.value)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


class StudentGroup(Base):
    __tablename__ = "groups"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    faculty: Mapped[str] = mapped_column(String(200))
    admission_year: Mapped[int] = mapped_column(Integer)
    students: Mapped[list[Student]] = relationship(back_populates="group")
    curriculum_items: Mapped[list[CurriculumItem]] = relationship(back_populates="group")


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(200), index=True)
    student_card: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    group_id: Mapped[int] = mapped_column(ForeignKey("groups.id", ondelete="RESTRICT"))
    group: Mapped[StudentGroup] = relationship(back_populates="students")
    grades: Mapped[list[Grade]] = relationship(back_populates="student")


class Discipline(Base):
    __tablename__ = "disciplines"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(250), index=True)
    credits: Mapped[int] = mapped_column(Integer)
    curriculum_items: Mapped[list[CurriculumItem]] = relationship(back_populates="discipline")


class CurriculumItem(Base):
    __tablename__ = "curriculum_items"
    __table_args__ = (
        UniqueConstraint("group_id", "discipline_id", "semester", name="uq_curriculum_group_disc_sem"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    group_id: Mapped[int] = mapped_column(ForeignKey("groups.id", ondelete="RESTRICT"))
    discipline_id: Mapped[int] = mapped_column(ForeignKey("disciplines.id", ondelete="RESTRICT"))
    semester: Mapped[int] = mapped_column(Integer, index=True)
    control_type: Mapped[str] = mapped_column(String(20), default=ControlType.exam.value)
    group: Mapped[StudentGroup] = relationship(back_populates="curriculum_items")
    discipline: Mapped[Discipline] = relationship(back_populates="curriculum_items")
    grades: Mapped[list[Grade]] = relationship(back_populates="curriculum_item")


class Grade(Base):
    __tablename__ = "grades"

    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id", ondelete="RESTRICT"), index=True)
    curriculum_item_id: Mapped[int] = mapped_column(
        ForeignKey("curriculum_items.id", ondelete="RESTRICT"), index=True
    )
    score: Mapped[int] = mapped_column(Integer)
    attempt: Mapped[int] = mapped_column(Integer)
    graded_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))
    comment: Mapped[str | None] = mapped_column(String(300), nullable=True)
    student: Mapped[Student] = relationship(back_populates="grades")
    curriculum_item: Mapped[CurriculumItem] = relationship(back_populates="grades")
