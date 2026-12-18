import json
import logging
import time
import uuid

from fastapi import Depends
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from starlette.responses import Response

from app.database import get_db
from app.models import Grade

REQUESTS = Counter("grades_requests_total", "HTTP requests", ["method", "route", "status"])
LATENCY = Histogram("grades_request_seconds", "HTTP latency", ["route"])
LOG = logging.getLogger("grades.requests")
LOG.setLevel(logging.INFO)
if not LOG.handlers:
    LOG.addHandler(logging.StreamHandler())
LOG.propagate = False

ACADEMIC_DEBTS = Gauge("grades_academic_debts", "Active unclosed academic debts (best score == 2)")
TOTAL_GRADES = Gauge("grades_total_records", "Total recorded grade attempts")
DATABASE_UP = Gauge("grades_database_up", "Database query succeeded on the latest scrape")


def count_active_debts(db) -> int:
    best_per_pair = (
        select(
            Grade.student_id,
            Grade.curriculum_item_id,
            func.max(Grade.score).label("best_score"),
        )
        .group_by(Grade.student_id, Grade.curriculum_item_id)
        .subquery()
    )
    debts = db.scalar(select(func.count()).select_from(best_per_pair).where(best_per_pair.c.best_score == 2))
    return int(debts or 0)


def install_observability(app):
    @app.middleware("http")
    async def observe(request, call_next):
        request_id = str(uuid.uuid4())
        started = time.monotonic()
        status_code = 500
        try:
            response = await call_next(request)
            status_code = response.status_code
            response.headers["X-Request-ID"] = request_id
            return response
        finally:
            route = getattr(request.scope.get("route"), "path", "unmatched")
            elapsed = time.monotonic() - started
            REQUESTS.labels(request.method, route, str(status_code)).inc()
            LATENCY.labels(route).observe(elapsed)
            LOG.log(
                logging.ERROR if status_code >= 500 else logging.INFO,
                json.dumps(
                    {
                        "time": time.time(),
                        "level": "ERROR" if status_code >= 500 else "INFO",
                        "event": "http_request",
                        "method": request.method,
                        "route": route,
                        "status": status_code,
                        "duration_seconds": round(elapsed, 6),
                        "request_id": request_id,
                    }
                ),
            )

    @app.get("/metrics", include_in_schema=False)
    def metrics(db=Depends(get_db)):
        try:
            debts = count_active_debts(db)
            total = int(db.scalar(select(func.count(Grade.id))) or 0)
        except SQLAlchemyError:
            db.rollback()
            DATABASE_UP.set(0)
            ACADEMIC_DEBTS.set(float("nan"))
            TOTAL_GRADES.set(float("nan"))
        else:
            DATABASE_UP.set(1)
            ACADEMIC_DEBTS.set(debts)
            TOTAL_GRADES.set(total)
        return Response(generate_latest(), headers={"Content-Type": CONTENT_TYPE_LATEST})
