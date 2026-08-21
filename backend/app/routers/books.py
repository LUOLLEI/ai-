"""错题本（分类）路由。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Book, ErrorRecord
from ..schemas import BookCreate, BookOut

router = APIRouter(prefix="/api/books", tags=["错题本"])


@router.get("", response_model=list[BookOut])
def list_books(db: Session = Depends(get_db)):
    """错题本列表（含各本错题数量）。"""
    rows = db.execute(
        select(Book, func.count(ErrorRecord.id))
        .outerjoin(ErrorRecord, ErrorRecord.book_id == Book.id)
        .group_by(Book.id)
        .order_by(Book.id)
    ).all()
    return [
        BookOut(
            id=b.id, name=b.name, color=b.color,
            error_count=cnt, created_at=b.created_at,
        )
        for b, cnt in rows
    ]


@router.post("", response_model=BookOut, status_code=201)
def create_book(payload: BookCreate, db: Session = Depends(get_db)):
    exists = db.scalar(select(Book).where(Book.name == payload.name))
    if exists:
        raise HTTPException(status_code=409, detail="同名错题本已存在")
    book = Book(name=payload.name, color=payload.color)
    db.add(book)
    db.commit()
    db.refresh(book)
    return BookOut(id=book.id, name=book.name, color=book.color,
                   error_count=0, created_at=book.created_at)


@router.delete("/{book_id}", status_code=204)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="错题本不存在")
    db.delete(book)  # cascade 删除其中错题
    db.commit()
