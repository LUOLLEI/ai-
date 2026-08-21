"""FastAPI 入口：CORS / 路由注册 / 建表 / 示例数据。"""
from datetime import timedelta

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models
from .database import SessionLocal, Base, engine
from .routers import books, chat, errors, export, ocr, settings
from .runtime_settings import get_settings
from .services.vector import vector_service

app = FastAPI(
    title="Recall · AI 智能错题本",
    version="1.0.0",
    description="AI 错题录入 / 解析 / 答疑 / 导出 API",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发环境放开；生产请收紧为前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(errors.router)
app.include_router(books.router)
app.include_router(chat.router)
app.include_router(ocr.router)
app.include_router(export.router)
app.include_router(settings.router)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)
    _seed_demo_data()
    print(f"[Recall] vector service: {'on' if vector_service.available else 'off(demo)'}")


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "service": "recall-backend",
        "vector": vector_service.available,
        "demo_mode": not bool(get_settings()["api_key"]),
    }


def _seed_demo_data() -> None:
    """首次启动写入演示错题本与错题，便于直接体验。"""
    db = SessionLocal()
    try:
        if db.query(models.Book).count() > 0:
            return
        books_data = [
            ("数学", "#007AFF"),
            ("物理", "#AF52DE"),
            ("英语", "#34C759"),
            ("化学", "#FF9500"),
        ]
        # (学科, 知识点, 题目, 解析, 复习次数, 是否掌握, 距今天数) —— 回拨创建时间，使趋势真实可见
        demo_errors = [
            ("数学", "函数单调性", "已知函数 f(x)=x³-3x²+2，求 f(x) 的单调递增区间。",
             "求导得 f′(x)=3x²-6x=3x(x-2)。令 f′(x)>0，解得 x<0 或 x>2，故单调递增区间为 (-∞,0)∪(2,+∞)。", 3, False, 63),
            ("物理", "牛顿第二定律", "质量 2kg 的物体受水平力 F=10N 作用，μ=0.2，g=10m/s²，求加速度 a。",
             "摩擦力 f=μmg=0.2×2×10=4N，合力 F合=10-4=6N，由 F=ma 得 a=3m/s²。", 1, False, 49),
            ("英语", "虚拟语气", "If I ___ (be) you, I would accept the offer. 填入正确形式。",
             "与现在事实相反，从句用过去式，be 动词用 were。答案：were。", 5, True, 42),
            ("化学", "物质的量", "标准状况下，11.2L CO₂ 中含多少个氧原子？(NA=6.02×10²³)",
             "n=11.2/22.4=0.5mol，每个 CO₂ 含 2 个 O，N(O)=0.5×2×NA=6.02×10²³ 个。", 0, False, 28),
            ("数学", "三角函数", "已知 sinθ=3/5，θ∈(π/2,π)，求 cosθ。",
             "由 sin²θ+cos²θ=1 得 cosθ=±4/5，θ 在第二象限 cosθ<0，故 cosθ=-4/5。", 2, False, 14),
            ("物理", "能量守恒", "小球从 h=5m 高处自由下落，不计阻力，落地速度 v 为多少？(g=10m/s²)",
             "机械能守恒：mgh=½mv²，v=√(2gh)=√(2×10×5)=10m/s。", 4, True, 7),
        ]
        book_map: dict[str, models.Book] = {}
        for name, color in books_data:
            b = models.Book(name=name, color=color)
            db.add(b)
            db.flush()
            book_map[name] = b
        base = models.utcnow()
        for subject, kp, q, analysis, review, mastered, days_ago in demo_errors:
            rec = models.ErrorRecord(
                book_id=book_map[subject].id, subject=subject,
                knowledge_point=kp, question=q, ai_analysis=analysis,
                review_count=review, mastered=mastered,
                created_at=base - timedelta(days=days_ago),
            )
            db.add(rec)
            db.flush()
            vector_service.add_error(
                rec.id,
                f"{subject} {kp} {q} {analysis}",
                {"subject": subject, "knowledge_point": kp, "question": q[:200]},
            )
        db.commit()
        print("[Recall] 已写入演示数据")
    finally:
        db.close()
