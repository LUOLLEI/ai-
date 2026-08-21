"""AI 答疑路由：会话管理 + 消息对话（自动召回向量库相似错题）。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ChatMessage, ChatSession
from ..schemas import MessageCreate, MessageOut, SessionCreate, SessionOut
from ..services.llm import llm_service
from ..services.vector import vector_service

router = APIRouter(prefix="/api/chat", tags=["AI 答疑"])


@router.get("/sessions", response_model=list[SessionOut])
def list_sessions(db: Session = Depends(get_db)):
    return db.scalars(
        select(ChatSession).order_by(ChatSession.updated_at.desc())
    ).all()


@router.post("/sessions", response_model=SessionOut, status_code=201)
def create_session(payload: SessionCreate, db: Session = Depends(get_db)):
    s = ChatSession(title=payload.title or "新对话")
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


@router.get("/sessions/{session_id}/messages", response_model=list[MessageOut])
def list_messages(session_id: int, db: Session = Depends(get_db)):
    if not db.get(ChatSession, session_id):
        raise HTTPException(status_code=404, detail="会话不存在")
    return db.scalars(
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.id)
    ).all()


@router.post("/sessions/{session_id}/messages", response_model=MessageOut, status_code=201)
def send_message(
    session_id: int, payload: MessageCreate, db: Session = Depends(get_db)
):
    session = db.get(ChatSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")

    # 1. 存用户消息
    user_msg = ChatMessage(session_id=session_id, role="user", content=payload.content)
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)

    # 2. 向量检索相关错题作为上下文
    related = vector_service.search(payload.content, top_k=3)
    related_text = ""
    if related:
        related_text = "\n".join(
            f"- [{r['subject']}·{r['knowledge_point']}] {r['question'][:150]}"
            for r in related
        )

    # 3. 组装历史并调用 LLM
    history = [
        {"role": m.role, "content": m.content}
        for m in db.scalars(
            select(ChatMessage)
            .where(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.id)
        ).all()
    ]
    try:
        r = llm_service.chat(history, related_errors=related_text)
        reply_content = r["reply"]
    except Exception:
        reply_content = "抱歉，AI 暂时无法回复，请稍后再试 🙏"

    # 4. 存助手回复
    reply = ChatMessage(
        session_id=session_id, role="assistant", content=reply_content
    )
    db.add(reply)
    session.title = payload.content[:24] if session.title == "新对话" else session.title
    db.commit()
    db.refresh(reply)
    return reply
