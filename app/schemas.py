from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models import ControlType, UserRole


class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=80, pattern=r"^[a-zA-Z0-9_.-]+$")
    password: str = Field(min_length=8, max_length=128)
    role: UserRole = UserRole.teacher


class UserLogin(BaseModel):
    username: str = Field(min_length=3, max_length=80)
    password: str = Field(min_length=1, max_length=128)


class UserRead(BaseModel):
    id: int
    username: str
    role: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    role: str


class GroupCreate(BaseModel):
    code: str = Field(min_length=2, max_length=30)
    faculty: str = Field(min_length=2, max_length=200)
    admission_year: int = Field(ge=2000, le=2100)


class GroupRead(GroupCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


class StudentCreate(BaseModel):
    full_name: str = Field(min_length=3, max_length=200)
    student_card: str = Field(min_length=3, max_length=40)
    group_id: int = Field(gt=0)


class StudentRead(StudentCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


class DisciplineCreate(BaseModel):
    code: str = Field(min_length=2, max_length=40)
    title: str = Field(min_length=2, max_length=250)
    credits: int = Field(ge=1, le=12)


class DisciplineRead(DisciplineCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


class CurriculumItemCreate(BaseModel):
    group_id: int = Field(gt=0)
    discipline_id: int = Field(gt=0)
    semester: int = Field(ge=1, le=12)
    control_type: ControlType = ControlType.exam


class CurriculumItemRead(BaseModel):
    id: int
    group_id: int
    discipline_id: int
    semester: int
    control_type: str
    model_config = ConfigDict(from_attributes=True)


class GradeCreate(BaseModel):
    student_id: int = Field(gt=0)
    curriculum_item_id: int = Field(gt=0)
    score: int = Field(ge=2, le=5)
    comment: str | None = Field(default=None, max_length=300)


class GradeRead(BaseModel):
    id: int
    student_id: int
    curriculum_item_id: int
    score: int
    attempt: int
    graded_at: datetime
    comment: str | None
    model_config = ConfigDict(from_attributes=True)


class StudentSummary(BaseModel):
    student_id: int
    full_name: str
    group_id: int
    total_grades: int
    passed_items: int
    academic_debts: int
    gpa: float | None


class GroupStats(BaseModel):
    group_id: int
    code: str
    students_count: int
    total_grades: int
    active_debts: int
    average_gpa: float | None
