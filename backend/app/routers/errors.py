"""错题 CRUD 路由：列表 / 新增 / 更新 / 删除 / 复习 / AI 解析 / 统计。"""
from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timedelta, timezone
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Book, ErrorRecord
from ..schemas import (
    AnalyzeOut,
    AnalyzeRequest,
    ErrorCreate,
    ErrorOut,
    ErrorUpdate,
    StatOut,
    TrendPoint,
)
from ..services.llm import llm_service
from ..services.vector import vector_service

router = APIRouter(prefix="/api/errors", tags=["错题"])


def _to_out(e: ErrorRecord) -> ErrorOut:
    return ErrorOut(
        id=e.id, book_id=e.book_id, book_name=e.book.name if e.book else "",
        subject=e.subject, knowledge_point=e.knowledge_point,
        question=e.question, ai_analysis=e.ai_analysis,
        review_count=e.review_count, mastered=e.mastered, created_at=e.created_at,
    )


@router.get("", response_model=list[ErrorOut])
def list_errors(
    book: int | None = None,
    q: str | None = None,
    mastered: bool | None = None,
    db: Session = Depends(get_db),
):
    """错题列表，支持按错题本 / 关键词 / 掌握状态过滤。"""
    stmt = select(ErrorRecord).order_by(ErrorRecord.created_at.desc())
    if book is not None:
        stmt = stmt.where(ErrorRecord.book_id == book)
    if mastered is not None:
        stmt = stmt.where(ErrorRecord.mastered == mastered)
    if q:
        kw = f"%{q}%"
        stmt = stmt.where(
            or_(
                ErrorRecord.question.like(kw),
                ErrorRecord.subject.like(kw),
                ErrorRecord.knowledge_point.like(kw),
            )
        )
    return [_to_out(e) for e in db.scalars(stmt).all()]


@router.post("", response_model=ErrorOut, status_code=201)
def create_error(payload: ErrorCreate, db: Session = Depends(get_db)):
    """新增错题：无解析时自动调用 DeepSeek 生成，并写入向量库。"""
    if not db.get(Book, payload.book_id):
        raise HTTPException(status_code=404, detail="错题本不存在")

    analysis = payload.ai_analysis
    knowledge_point = payload.knowledge_point
    if not analysis:
        r = llm_service.analyze_error(payload.question, payload.subject)
        analysis = r["ai_analysis"]
        knowledge_point = knowledge_point or r["knowledge_point"]

    rec = ErrorRecord(
        book_id=payload.book_id, subject=payload.subject,
        knowledge_point=knowledge_point, question=payload.question,
        ai_analysis=analysis,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)

    vector_service.add_error(
        rec.id,
        f"{payload.subject} {knowledge_point} {payload.question} {analysis}",
        {
            "subject": payload.subject,
            "knowledge_point": knowledge_point,
            "question": payload.question[:200],
        },
    )
    return _to_out(rec)


@router.patch("/{error_id}", response_model=ErrorOut)
def update_error(error_id: int, payload: ErrorUpdate, db: Session = Depends(get_db)):
    rec = db.get(ErrorRecord, error_id)
    if not rec:
        raise HTTPException(status_code=404, detail="错题不存在")
    if payload.book_id is not None:
        if not db.get(Book, payload.book_id):
            raise HTTPException(status_code=404, detail="错题本不存在")
        rec.book_id = payload.book_id
    for field in ("subject", "knowledge_point", "question", "ai_analysis", "mastered"):
        val = getattr(payload, field)
        if val is not None:
            setattr(rec, field, val)
    db.commit()
    db.refresh(rec)

    vector_service.update_error(
        rec.id,
        f"{rec.subject} {rec.knowledge_point} {rec.question} {rec.ai_analysis}",
        {
            "subject": rec.subject,
            "knowledge_point": rec.knowledge_point,
            "question": rec.question[:200],
        },
    )
    return _to_out(rec)


@router.delete("/{error_id}", status_code=204)
def delete_error(error_id: int, db: Session = Depends(get_db)):
    rec = db.get(ErrorRecord, error_id)
    if not rec:
        raise HTTPException(status_code=404, detail="错题不存在")
    db.delete(rec)
    db.commit()
    vector_service.delete_error(error_id)


@router.post("/{error_id}/review", response_model=ErrorOut)
def review_error(error_id: int, db: Session = Depends(get_db)):
    """复习一次：次数 +1；达到 5 次自动标记掌握。"""
    rec = db.get(ErrorRecord, error_id)
    if not rec:
        raise HTTPException(status_code=404, detail="错题不存在")
    rec.review_count += 1
    if rec.review_count >= 5:
        rec.mastered = True
    db.commit()
    db.refresh(rec)
    return _to_out(rec)


@router.post("/analyze", response_model=AnalyzeOut)
def analyze(payload: AnalyzeRequest):
    """独立 AI 解析接口（录入前预览用）。"""
    r = llm_service.analyze_error(payload.question, payload.subject)
    return AnalyzeOut(**r)


def _build_trend(errors_all: list[ErrorRecord]) -> list[TrendPoint]:
    """基于真实 created_at 还原近 10 周趋势（非演示数据）。

    - value:       截至该周累计已掌握的错题数（掌握成长曲线）
    - cumulative:  截至该周累计收录的错题数（真实收录量）
    """
    if not errors_all:
        return []

    def _naive(dt):
        return dt.replace(tzinfo=None) if dt.tzinfo else dt

    now = datetime.now(timezone.utc).replace(tzinfo=None)  # 趋势右端对齐到今天
    points = 10
    span_days = 63  # ~9 周
    step = timedelta(days=span_days / (points - 1))  # 每点间隔 7 天
    start = now - timedelta(days=span_days)

    trend: list[TrendPoint] = []
    for i in range(points):
        t = start + step * i
        upto = [e for e in errors_all if _naive(e.created_at) <= t]
        mastered_cnt = sum(1 for e in upto if e.mastered)
        trend.append(
            TrendPoint(label=t.strftime("%m/%d"), value=mastered_cnt, cumulative=len(upto))
        )
    return trend


@router.get("/stats", response_model=StatOut)
def stats(db: Session = Depends(get_db)):
    """全量统计：总数 / 待复习 / 已掌握 / 掌握率 / 学科分布 / 真实趋势。"""
    total = db.scalar(select(func.count(ErrorRecord.id))) or 0
    mastered = db.scalar(
        select(func.count(ErrorRecord.id)).where(ErrorRecord.mastered.is_(True))
    ) or 0
    rows = db.execute(
        select(ErrorRecord.subject, func.count(ErrorRecord.id))
        .group_by(ErrorRecord.subject)
    ).all()
    by_subject = [{"subject": s, "count": c} for s, c in rows]
    errors_all = db.scalars(select(ErrorRecord)).all()
    return StatOut(
        total=total,
        pending=total - mastered,
        mastered=mastered,
        mastery_rate=round(mastered / total * 100, 1) if total else 0.0,
        by_subject=by_subject,
        trend=_build_trend(errors_all),
    )
