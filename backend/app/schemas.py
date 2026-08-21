"""Pydantic Schema：请求 / 响应模型。"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


# ---------- Book ----------
class BookCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    color: str = "#007AFF"


class BookOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    color: str
    error_count: int = 0
    created_at: datetime


# ---------- ErrorRecord ----------
class ErrorCreate(BaseModel):
    book_id: int
    subject: str = Field(min_length=1, max_length=32)
    knowledge_point: str = ""
    question: str = Field(min_length=1)
    ai_analysis: str = ""


class ErrorUpdate(BaseModel):
    book_id: Optional[int] = None
    subject: Optional[str] = None
    knowledge_point: Optional[str] = None
    question: Optional[str] = None
    ai_analysis: Optional[str] = None
    mastered: Optional[bool] = None


class ErrorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    book_id: int
    book_name: str = ""
    subject: str
    knowledge_point: str
    question: str
    ai_analysis: str
    review_count: int
    mastered: bool
    created_at: datetime


# ---------- AI 解析 ----------
class AnalyzeRequest(BaseModel):
    question: str
    subject: str = "数学"


class AnalyzeOut(BaseModel):
    ai_analysis: str
    knowledge_point: str
    demo: bool = False


# ---------- Chat ----------
class SessionCreate(BaseModel):
    title: str = "新对话"


class SessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    created_at: datetime
    updated_at: datetime


class MessageCreate(BaseModel):
    content: str = Field(min_length=1)


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    session_id: int
    role: str
    content: str
    created_at: datetime


# ---------- OCR ----------
class OcrOut(BaseModel):
    raw_text: str
    structured: dict
    demo: bool = False


# ---------- 统计 ----------
class TrendPoint(BaseModel):
    """趋势单点：基于真实错题 created_at 还原的累计值。"""
    label: str          # 该周标签，如 "05/20"
    value: int          # 截至该周的累计已掌握错题数
    cumulative: int     # 截至该周的累计收录错题数（真实收录量）


class StatOut(BaseModel):
    total: int
    pending: int
    mastered: int
    mastery_rate: float
    by_subject: list[dict]
    trend: list[TrendPoint] = []   # 近 10 周真实趋势（非演示数据）
