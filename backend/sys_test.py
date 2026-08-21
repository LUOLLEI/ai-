"""Recall 后端系统测试：正常流程 + 异常边界 + AI 功能。"""
import httpx
import sys

BASE = "http://127.0.0.1:8000"
passed = 0
failed = 0


def check(name, cond, detail=""):
    global passed, failed
    if cond:
        passed += 1
        print(f"[PASS] {name}")
    else:
        failed += 1
        print(f"[FAIL] {name}  -> {detail}")
    return cond


created = []  # (kind, id)

try:
    with httpx.Client(base_url=BASE, timeout=90) as c:
        # 1. 创建错题本
        r = c.post("/api/books", json={"name": "系统测试本", "color": "#FF3B30"})
        check("创建错题本 201", r.status_code == 201, r.status_code)
        book_id = r.json()["id"]
        created.append(("book", book_id))

        # 2. 含 < > 的不等式错题（应触发自动 AI 解析）
        r = c.post("/api/errors", json={
            "book_id": book_id, "subject": "数学",
            "question": "解不等式 x<5 且 x>0", "ai_analysis": "",
        })
        check("含<的不等式错题 201", r.status_code == 201, r.status_code)
        a = r.json().get("ai_analysis")
        check("自动AI解析真实非空(非demo)", bool(a) and not str(a).startswith("【演示"), "ai_analysis=" + str(a)[:30])

        # 3. 导出该本 PDF：检查 200 + 中文文件名编码
        r = c.get(f"/api/export/pdf?book={book_id}")
        check("导出本PDF 200", r.status_code == 200 and "application/pdf" in r.headers.get("content-type", ""), r.status_code)
        cd = r.headers.get("content-disposition", "")
        check("PDF文件名 RFC5987(filename*)", "filename*" in cd, repr(cd[:90]))

        # 4. 含 < > & 的错题，再导出全部 -> 验证 ReportLab XML 崩溃
        r2 = c.post("/api/errors", json={
            "book_id": book_id, "subject": "化学",
            "question": "判断 2<3 & 4>1 是否成立", "ai_analysis": "当 a<b 且 c>d 时成立",
        })
        check("含<>&错题 201", r2.status_code == 201, r2.status_code)
        r = c.get("/api/export/pdf")
        check("导出全部PDF(含特殊字符) 200", r.status_code == 200, f"status={r.status_code}")
        if r.status_code != 200:
            print("   !! PDF 导出可能因特殊字符 XML 崩溃:", r.text[:200])

        # 5. 空消息 -> 422
        sess = c.post("/api/chat/sessions", json={"title": "系统测试会话"}).json()
        created.append(("sess", sess["id"]))
        r = c.post(f"/api/chat/sessions/{sess['id']}/messages", json={"content": ""})
        check("空消息 422", r.status_code == 422, r.status_code)

        # 6. 不存在的错题本 -> 404
        r = c.post("/api/errors", json={"book_id": 999999, "subject": "数学", "question": "q"})
        check("不存在的错题本 404", r.status_code == 404, r.status_code)

        # 7. 删除不存在错题 -> 404
        r = c.delete("/api/errors/999999")
        check("删除不存在错题 404", r.status_code == 404, r.status_code)

        # 8. AI 答疑真实回复
        r = c.post(f"/api/chat/sessions/{sess['id']}/messages", json={"content": "什么是函数，举例说明"})
        check("AI答疑回复 201", r.status_code == 201 and bool(r.json().get("content")), r.status_code)
        content = r.json().get("content")
        check("AI答疑真实回复(非demo)", bool(content) and not str(content).startswith("【演示"), "content=" + str(content)[:30])

        # 9. 空错题本导出 PDF
        eb = c.post("/api/books", json={"name": "空本"}).json()
        created.append(("book", eb["id"]))
        r = c.get(f"/api/export/pdf?book={eb['id']}")
        check("空错题本PDF 200", r.status_code == 200, r.status_code)

finally:
    try:
        with httpx.Client(base_url=BASE, timeout=30) as c:
            for kind, idv in created:
                if kind == "book":
                    c.delete(f"/api/books/{idv}")
                elif kind == "sess":
                    c.delete(f"/api/chat/sessions/{idv}")
    except Exception as e:
        print("cleanup warn:", e)

print(f"\n=== 结果: PASS={passed} FAIL={failed} ===")
sys.exit(1 if failed else 0)
