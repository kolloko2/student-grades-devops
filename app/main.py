from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.responses import HTMLResponse
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import engine, get_db
from app.models import CurriculumItem, Discipline, Grade, Student, StudentGroup, User
from app.observability import install_observability
from app.schemas import (
    CurriculumItemCreate,
    CurriculumItemRead,
    DisciplineCreate,
    DisciplineRead,
    GradeCreate,
    GradeRead,
    GroupCreate,
    GroupRead,
    GroupStats,
    StudentCreate,
    StudentRead,
    StudentSummary,
    TokenResponse,
    UserLogin,
    UserRead,
    UserRegister,
)
from app.security import create_access_token, get_current_user, hash_password, verify_password
from app.web import WEB_UI_HTML


@asynccontextmanager
async def lifespan(_: FastAPI):
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    yield


app = FastAPI(title=get_settings().app_name, version="0.1.0", lifespan=lifespan)
install_observability(app)


def commit_or_conflict(db: Session, detail: str):
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail=detail) from exc


@app.get("/", response_class=HTMLResponse, tags=["web"])
def index():
    return HTMLResponse(content=WEB_UI_HTML)


@app.get("/health", tags=["service"])
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Database unavailable") from exc
    return {"status": "ok", "environment": get_settings().app_env}


@app.get("/version", tags=["service"])
def version():
    settings = get_settings()
    return {"version": settings.app_version, "instance": settings.instance_id}


@app.post("/auth/register", response_model=UserRead, status_code=status.HTTP_201_CREATED, tags=["auth"])
def register(payload: UserRegister, db: Session = Depends(get_db)):
    user = User(
        username=payload.username,
        password_hash=hash_password(payload.password),
        role=payload.role.value,
    )
    db.add(user)
    commit_or_conflict(db, "Пользователь с таким логином уже существует")
    db.refresh(user)
    return user


@app.post("/auth/login", response_model=TokenResponse, tags=["auth"])
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == payload.username))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверный логин или пароль")
    token = create_access_token(user.username, user.role)
    return TokenResponse(access_token=token, username=user.username, role=user.role)


@app.get("/auth/me", response_model=UserRead, tags=["auth"])
def auth_me(current_user: User = Depends(get_current_user)):
    return current_user


@app.post("/groups", response_model=GroupRead, status_code=status.HTTP_201_CREATED, tags=["groups"])
def create_group(
    payload: GroupCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    group = StudentGroup(**payload.model_dump())
    db.add(group)
    commit_or_conflict(db, "Группа с таким кодом уже существует")
    db.refresh(group)
    return group


@app.get("/groups", response_model=list[GroupRead], tags=["groups"])
def list_groups(db: Session = Depends(get_db)):
    return db.scalars(select(StudentGroup).order_by(StudentGroup.code)).all()


@app.get("/groups/{group_id}/stats", response_model=GroupStats, tags=["groups"])
def group_stats(group_id: int, db: Session = Depends(get_db)):
    group = db.get(StudentGroup, group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Учебная группа не найдена")
    student_ids = list(db.scalars(select(Student.id).where(Student.group_id == group_id)).all())
    if not student_ids:
        return GroupStats(
            group_id=group.id,
            code=group.code,
            students_count=0,
            total_grades=0,
            active_debts=0,
            average_gpa=None,
        )
    grades = db.scalars(select(Grade).where(Grade.student_id.in_(student_ids))).all()
    best_by_pair: dict[tuple[int, int], int] = {}
    for record in grades:
        key = (record.student_id, record.curriculum_item_id)
        prev = best_by_pair.get(key)
        if prev is None or record.score > prev:
            best_by_pair[key] = record.score
    active_debts = sum(1 for score in best_by_pair.values() if score == 2)
    avg_gpa = round(sum(best_by_pair.values()) / len(best_by_pair), 2) if best_by_pair else None
    return GroupStats(
        group_id=group.id,
        code=group.code,
        students_count=len(student_ids),
        total_grades=len(grades),
        active_debts=active_debts,
        average_gpa=avg_gpa,
    )


@app.post("/students", response_model=StudentRead, status_code=status.HTTP_201_CREATED, tags=["students"])
def create_student(
    payload: StudentCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    if db.get(StudentGroup, payload.group_id) is None:
        raise HTTPException(status_code=404, detail="Учебная группа не найдена")
    student = Student(**payload.model_dump())
    db.add(student)
    commit_or_conflict(db, "Студент с таким номером студбилета уже существует")
    db.refresh(student)
    return student


@app.get("/students", response_model=list[StudentRead], tags=["students"])
def list_students(
    group_id: int | None = Query(default=None, gt=0),
    full_name: str | None = Query(default=None, min_length=1),
    db: Session = Depends(get_db),
):
    query = select(Student).order_by(Student.full_name)
    if group_id:
        query = query.where(Student.group_id == group_id)
    if full_name:
        query = query.where(Student.full_name.ilike(f"%{full_name}%"))
    return db.scalars(query).all()


@app.get("/students/{student_id}/summary", response_model=StudentSummary, tags=["students"])
def student_summary(student_id: int, db: Session = Depends(get_db)):
    student = db.get(Student, student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Студент не найден")
    grades = db.scalars(select(Grade).where(Grade.student_id == student_id)).all()
    best_by_item: dict[int, int] = {}
    for record in grades:
        prev = best_by_item.get(record.curriculum_item_id)
        if prev is None or record.score > prev:
            best_by_item[record.curriculum_item_id] = record.score
    passed_items = sum(1 for score in best_by_item.values() if score >= 3)
    academic_debts = sum(1 for score in best_by_item.values() if score == 2)
    gpa = round(sum(best_by_item.values()) / len(best_by_item), 2) if best_by_item else None
    return StudentSummary(
        student_id=student.id,
        full_name=student.full_name,
        group_id=student.group_id,
        total_grades=len(grades),
        passed_items=passed_items,
        academic_debts=academic_debts,
        gpa=gpa,
    )


@app.post(
    "/disciplines", response_model=DisciplineRead, status_code=status.HTTP_201_CREATED, tags=["disciplines"]
)
def create_discipline(
    payload: DisciplineCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    discipline = Discipline(**payload.model_dump())
    db.add(discipline)
    commit_or_conflict(db, "Дисциплина с таким кодом уже существует")
    db.refresh(discipline)
    return discipline


@app.get("/disciplines", response_model=list[DisciplineRead], tags=["disciplines"])
def list_disciplines(db: Session = Depends(get_db)):
    return db.scalars(select(Discipline).order_by(Discipline.code)).all()


@app.post(
    "/curriculum", response_model=CurriculumItemRead, status_code=status.HTTP_201_CREATED, tags=["curriculum"]
)
def create_curriculum_item(
    payload: CurriculumItemCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    if db.get(StudentGroup, payload.group_id) is None:
        raise HTTPException(status_code=404, detail="Учебная группа не найдена")
    if db.get(Discipline, payload.discipline_id) is None:
        raise HTTPException(status_code=404, detail="Дисциплина не найдена")
    item = CurriculumItem(
        group_id=payload.group_id,
        discipline_id=payload.discipline_id,
        semester=payload.semester,
        control_type=payload.control_type.value,
    )
    db.add(item)
    commit_or_conflict(db, "Эта дисциплина уже включена в учебный план группы в данном семестре")
    db.refresh(item)
    return item


@app.get("/curriculum", response_model=list[CurriculumItemRead], tags=["curriculum"])
def list_curriculum(
    group_id: int | None = Query(default=None, gt=0),
    semester: int | None = Query(default=None, ge=1, le=12),
    db: Session = Depends(get_db),
):
    query = select(CurriculumItem).order_by(CurriculumItem.semester, CurriculumItem.id)
    if group_id:
        query = query.where(CurriculumItem.group_id == group_id)
    if semester:
        query = query.where(CurriculumItem.semester == semester)
    return db.scalars(query).all()


@app.post("/grades", response_model=GradeRead, status_code=status.HTTP_201_CREATED, tags=["grades"])
def create_grade(
    payload: GradeCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    student = db.get(Student, payload.student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Студент не найден")
    item = db.get(CurriculumItem, payload.curriculum_item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Пункт учебного плана не найден")
    if student.group_id != item.group_id:
        raise HTTPException(
            status_code=409,
            detail="Нельзя выставить оценку по дисциплине из учебного плана другой группы",
        )

    existing_passed = db.scalar(
        select(func.count(Grade.id)).where(
            Grade.student_id == payload.student_id,
            Grade.curriculum_item_id == payload.curriculum_item_id,
            Grade.score >= 3,
        )
    )
    if existing_passed:
        raise HTTPException(status_code=409, detail="Дисциплина уже успешно сдана этим студентом")

    attempt_count = db.scalar(
        select(func.count(Grade.id)).where(
            Grade.student_id == payload.student_id,
            Grade.curriculum_item_id == payload.curriculum_item_id,
        )
    )
    if attempt_count >= get_settings().max_grade_attempts:
        raise HTTPException(
            status_code=409,
            detail="Превышен лимит попыток сдачи по дисциплине",
        )

    grade = Grade(
        student_id=payload.student_id,
        curriculum_item_id=payload.curriculum_item_id,
        score=payload.score,
        attempt=int(attempt_count or 0) + 1,
        comment=payload.comment,
    )
    db.add(grade)
    db.commit()
    db.refresh(grade)
    return grade


@app.get("/grades", response_model=list[GradeRead], tags=["grades"])
def list_grades(
    student_id: int | None = Query(default=None, gt=0),
    curriculum_item_id: int | None = Query(default=None, gt=0),
    debts_only: bool = False,
    db: Session = Depends(get_db),
):
    query = select(Grade).order_by(Grade.graded_at.desc(), Grade.id.desc())
    if student_id:
        query = query.where(Grade.student_id == student_id)
    if curriculum_item_id:
        query = query.where(Grade.curriculum_item_id == curriculum_item_id)
    if debts_only:
        query = query.where(Grade.score == 2)
    return db.scalars(query).all()
