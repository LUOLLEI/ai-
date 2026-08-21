"""接口冒烟测试（临时）"""
import httpx

BASE = "http://127.0.0.1:8000"
c = httpx.Client(base_url=BASE, timeout=30)

# 1. AI 解析
r = c.post("/api/errors/analyze", json={"question": "求函数 y=x²-4x+3 的顶点坐标", "subject": "数学"})
print("analyze:", r.status_code, r.json().get("knowledge_point"), "demo=", r.json().get("demo"))

# 2. 新增错题（自动 AI 解析 + 向量入库）
r = c.post("/api/errors", json={
    "book_id": 1, "subject": "数学", "knowledge_point": "",
    "question": "解不等式 2x-5 > 1",
})
j = r.json()
print("create:", r.status_code, "id=", j.get("id"), "kp=", j.get("knowledge_point"), "has_analysis=", bool(j.get("ai_analysis")))

# 3. 聊天会话
r = c.post("/api/chat/sessions", json={"title": "接口测试"})
sid = r.json()["id"]
print("session:", r.status_code, "id=", sid)

# 4. 发消息（触发向量召回 + LLM demo）
r = c.post(f"/api/chat/sessions/{sid}/messages", json={"content": "帮我讲讲怎么解不等式"})
print("message:", r.status_code, "reply_head=", r.json()["content"][:40].replace("\n", " "))

# 5. 复习
r = c.post("/api/errors/1/review")
print("review:", r.status_code, "count=", r.json().get("review_count"))

# 6. PDF 导出
r = c.get("/api/export/pdf")
print("pdf:", r.status_code, "content-type=", r.headers.get("content-type"), "bytes=", len(r.content), "head=", r.content[:4])

# 7. 搜索过滤
r = c.get("/api/errors", params={"q": "单调", "mastered": False})
print("filter:", r.status_code, "matched=", len(r.json()))

# 8. 删除测试错题
r = c.delete(f"/api/errors/{j['id']}")
print("delete:", r.status_code)
