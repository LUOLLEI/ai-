"""PDF 导出路由：按错题本导出错题集。"""
from datetime import datetime
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Book, ErrorRecord
from ..services.pdf_service import build_error_pdf

router = APIRouter(prefix="/api/export", tags=["导出"])


@router.get("/pdf")
def export_pdf(book: int | None = None, db: Session = Depends(get_db)):
    """导出 PDF：book 为空导出全部，否则导出指定错题本。"""
    if book is not None and not db.get(Book, book):
        raise HTTPException(status_code=404, detail="错题本不存在")

    stmt = select(ErrorRecord).order_by(ErrorRecord.id)
    if book is not None:
        stmt = stmt.where(ErrorRecord.book_id == book)
    records = db.scalars(stmt).all()

    book_name = db.get(Book, book).name if book else "全部错题"
    errors = [
        {
            "question": r.question,
            "ai_analysis": r.ai_analysis,
            "subject": r.subject,
            "knowledge_point": r.knowledge_point,
            "review_count": r.review_count,
        }
        for r in records
    ]
    stats = {
        "total": len(errors),
        "pending": sum(1 for r in records if not r.mastered),
        "mastered": sum(1 for r in records if r.mastered),
    }
    pdf_bytes = build_error_pdf(book_name, errors, stats)

    fname = f"Recall错题集_{book_name}_{datetime.now():%Y%m%d}.pdf"
    ascii_name = fname.encode("ascii", "ignore").decode() or "recall.pdf"
    disp = f"attachment; filename=\"{ascii_name}\"; filename*=UTF-8''{quote(fname)}"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": disp},
    )
