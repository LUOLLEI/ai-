"""Recall 全功能接口测试 —— 逐一验证前端每个按钮背后的后端接口。

覆盖：错题本(列出/新建/计数)、错题(列表/搜索/筛选/新建/编辑PATCH/删除/复习/标记掌握/AI解析)、
AI答疑(会话列表/新建/消息列表/发送)、OCR、PDF导出、模型设置(读取/保存/测试)、health。
每个用例打印 PASS/FAIL，最后汇总。
"""
import io
import sys

import httpx

BASE = "http://127.0.0.1:8000"
results: list[tuple[str, bool, str]] = []


def check(name: str, cond: bool, detail: str = ""):
    results.append((name, cond, detail))
    mark = "PASS" if cond else "FAIL"
    print(f"[{mark}] {name}" + (f"  -> {detail}" if detail else ""))


# 生成一张 1x1 白色 PNG 用于 OCR 测试
PNG = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\xf8\xcf\xc0"
    b"\xf0\x1f\x00\x05\x05\x02\x00\x8d\xae\x9c\xc8\x00\x00\x00\x00IEND\xaeB`\x82"
)


def main():
    c = httpx.Client(timeout=90, base_url=BASE + "/api")
    try:
        # ---------- health ----------
        h = c.get("/health").json()
        check("health 接口可达", h.get("status") == "ok", str(h))
        check("health 显示 demo_mode=false(真实模型)", h.get("demo_mode") is False)

        # ---------- 错题本：列出 ----------
        books = c.get("/books").json()
        check("错题本列表可加载", isinstance(books, list) and len(books) >= 1, f"count={len(books)}")
        book_id = books[0]["id"]
        check("错题本含 error_count 计数", "error_count" in books[0], str(books[0].get("error_count")))

        # ---------- 错题本：新建 ----------
        nb = c.post("/books", json={"name": "功能测试本", "color": "#FF9500"}).json()
        check("新建错题本成功", nb.get("id") and nb.get("name") == "功能测试本", str(nb))
        new_book_id = nb["id"]
        # 确认出现在列表
        after = c.get("/books").json()
        check("新建后错题本出现在列表中", any(b["id"] == new_book_id for b in after))

        # ---------- 错题：列表(默认) ----------
        errs = c.get("/errors").json()
        check("错题列表可加载", isinstance(errs, list), f"count={len(errs)}")
        total_before = len(errs)

        # ---------- 错题：新建 ----------
        payload = {
            "book_id": new_book_id,
            "subject": "数学",
            "knowledge_point": "二次函数",
            "question": "解不等式 2x > 4 的解集是什么？",
            "ai_analysis": "",
        }
        e = c.post("/errors", json=payload).json()
        check("新建错题成功", e.get("id") and e.get("question") == payload["question"], str(e))
        eid = e["id"]

        # ---------- 错题：编辑(关键！PATCH 应原地更新,不新增) ----------
        before = len(c.get("/errors").json())
        patch = {"subject": "物理", "knowledge_point": "力学", "question": "修改后的题干", "ai_analysis": "修改后的解析"}
        pe = c.patch(f"/errors/{eid}", json=patch).json()
        check("编辑后 subject 更新", pe.get("subject") == "物理", str(pe.get("subject")))
        check("编辑后 question 更新", pe.get("question") == "修改后的题干")
        after_edit = len(c.get("/errors").json())
        check("编辑不新增重复记录(计数不变)", after_edit == before, f"before={before} after={after_edit}")

        # ---------- 错题：搜索 ----------
        sr = c.get("/errors", params={"q": "修改后的题干"}).json()
        check("搜索能命中关键词", any(x["id"] == eid for x in sr), f"命中={len(sr)}")
        sr2 = c.get("/errors", params={"q": "不存在的关键词zzz"}).json()
        check("搜索无结果时返回空列表", isinstance(sr2, list) and len(sr2) == 0)

        # ---------- 错题：筛选 mastered ----------
        fm = c.get("/errors", params={"mastered": "true"}).json()
        check("筛选 mastered=true 只返回已掌握", all(x.get("mastered") for x in fm), f"count={len(fm)}")
        fa = c.get("/errors", params={"mastered": "false"}).json()
        check("筛选 mastered=false 只返回未掌握", all(not x.get("mastered") for x in fa))

        # ---------- 错题：按 book 过滤 ----------
        berr = c.get("/errors", params={"book": new_book_id}).json()
        check("按 book 过滤只返回该本错题", all(x["book_id"] == new_book_id for x in berr), f"count={len(berr)}")

        # ---------- 错题：AI 解析(真实模型) ----------
        an = c.post("/errors/analyze", json={"question": "求 y=x^2-4x+3 的顶点坐标", "subject": "数学"}).json()
        check("AI 解析返回非空解析", bool(an.get("ai_analysis")), str(an.get("ai_analysis"))[:40])

        # ---------- 错题：复习(review_count+1) ----------
        rv = c.post(f"/errors/{eid}/review").json()
        check("复习使 review_count+1", rv.get("review_count") == 1, str(rv.get("review_count")))

        # ---------- 错题：标记掌握(PATCH mastered) ----------
        m = c.patch(f"/errors/{eid}", json={"mastered": True}).json()
        check("标记掌握成功(mastered=true)", m.get("mastered") is True)

        # ---------- 错题：删除 ----------
        c.delete(f"/errors/{eid}")
        del_list = c.get("/errors").json()
        check("删除后该错题不再出现", not any(x["id"] == eid for x in del_list))
        del_book_list = len(c.get("/errors", params={"book": new_book_id}).json())
        check("删除后该本错题数为0", del_book_list == 0, f"count={del_book_list}")

        # ---------- AI 答疑：会话列表 ----------
        sess = c.get("/chat/sessions").json()
        check("会话列表可加载", isinstance(sess, list), f"count={len(sess)}")

        # ---------- AI 答疑：新建会话 ----------
        ns = c.post("/chat/sessions", json={"title": "测试会话"}).json()
        check("新建会话成功", ns.get("id") and ns.get("title") == "测试会话", str(ns))
        sid = ns["id"]

        # ---------- AI 答疑：消息列表(空) ----------
        msgs0 = c.get(f"/chat/sessions/{sid}/messages").json()
        check("新会话消息列表为空数组", isinstance(msgs0, list) and len(msgs0) == 0)

        # ---------- AI 答疑：发送消息 ----------
        rm = c.post(f"/chat/sessions/{sid}/messages", json={"content": "什么是牛顿第二定律？"}).json()
        check("发送消息返回助手回复(非空)", bool(rm.get("content")), str(rm.get("content"))[:40])
        check("助手回复非演示模式", not str(rm.get("content", "")).startswith("【演示"))

        # ---------- AI 答疑：消息列表(含两条) ----------
        msgs1 = c.get(f"/chat/sessions/{sid}/messages").json()
        check("会话内可拉取历史(用户+助手)", len(msgs1) >= 2, f"count={len(msgs1)}")
        roles = {m["role"] for m in msgs1}
        check("历史含 user 与 assistant 两种角色", "user" in roles and "assistant" in roles, str(roles))

        # ---------- OCR 上传 ----------
        files = {"file": ("t.png", io.BytesIO(PNG), "image/png")}
        oc = c.post("/ocr/upload", files=files).json()
        check("OCR 上传返回结构化结果", "structured" in oc, str(oc)[:60])

        # ---------- PDF 导出(特殊字符不崩) ----------
        # 先造一条含 < > & 的错题验证此前修复
        c.post("/errors", json={
            "book_id": book_id, "subject": "化学", "knowledge_point": "离子反应",
            "question": "比较 a < b 与 c > d 的关系 & 说明", "ai_analysis": "A & B < C > D 说明如下",
        })
        rpdf = c.get("/export/pdf", params={"book": book_id})
        check("PDF 导出返回 200 且为 PDF", rpdf.status_code == 200 and rpdf.content[:4] == b"%PDF", f"code={rpdf.status_code} size={len(rpdf.content)}")
        cd = rpdf.headers.get("content-disposition", "")
        check("PDF 中文文件名 RFC5987 编码", "filename*=UTF-8" in cd, cd[:50])

        # ---------- 模型设置：读取 ----------
        gs = c.get("/settings").json()
        check("设置读取返回 configured", gs.get("configured") is True, str(gs.get("configured")))
        check("设置读取不泄露明文 Key", "api_key" not in gs and "api_key_masked" in gs)

        # ---------- 模型设置：保存(原值回写) ----------
        us = c.put("/settings", json={"model": gs["model"], "base_url": gs["base_url"]}).json()
        check("设置保存后配置不变", us.get("model") == gs["model"] and us.get("base_url") == gs["base_url"])

        # ---------- 模型设置：测试连接 ----------
        ts = c.post("/settings/test").json()
        check("设置测试连接 ok=true", ts.get("ok") is True, str(ts.get("message")))

        # ---------- 异常：不存在的错题 DELETE ----------
        d404 = c.delete("/errors/999999")
        check("删除不存在错题返回 404", d404.status_code == 404, f"code={d404.status_code}")

        # ---------- 异常：新建错题缺少必填 ----------
        b422 = c.post("/errors", json={"subject": "数学"})
        check("新建错题缺 question 返回 422", b422.status_code == 422, f"code={b422.status_code}")

    except Exception as ex:
        check("测试执行异常", False, f"{type(ex).__name__}: {ex}")
    finally:
        c.close()

    # ---------- 汇总 ----------
    total = len(results)
    passed = sum(1 for _, ok, _ in results if ok)
    print("\n" + "=" * 50)
    print(f"总计 {total} 项，通过 {passed}，失败 {total - passed}")
    print("=" * 50)
    for name, ok, detail in results:
        if not ok:
            print(f"  FAIL: {name}  ({detail})")
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
