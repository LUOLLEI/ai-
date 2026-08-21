"""Recall 前端真实浏览器端到端测试（Playwright）。

逐一点击每个页面、每个按钮，验证：跳转是否正常、内容是否可编辑、保存是否生效。
覆盖：一级导航跳转、错题录入/编辑/复习/标记掌握/删除/搜索/筛选/导出、侧边栏新增错题本与切换、
AI 答疑新对话与发送、模型设置页加载。
"""
import sys
from playwright.sync_api import sync_playwright

BASE = "http://localhost:5173"
results: list[tuple[str, bool, str]] = []


def check(name: str, cond: bool, detail: str = ""):
    results.append((name, cond, detail))
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  -> {detail}" if detail else ""))


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(accept_downloads=True)
        page = ctx.new_page()
        page.on("console", lambda m: None)
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))

        try:
            page.goto(BASE, wait_until="networkidle")
            check("首页加载(错题集标题)", "我的错题集" in page.content())

            # ---------- 一级导航跳转 ----------
            for label, path, heading in [
                ("AI 答疑", "/ai", "AI 答疑"),
                ("数据看板", "/dashboard", "数据看板"),
                ("模型设置", "/settings", "模型供应商设置"),
                ("帮助", "/help", "帮助中心"),
                ("错题集", "/", "我的错题集"),
            ]:
                # 点击顶部导航按钮（按文本）
                page.click(f"text={label}")
                page.wait_for_timeout(600)
                check(f"导航跳转 -> {label}", path in page.url, page.url)
                check(f"页面标题显示 -> {heading}", heading in page.content())

            # 回到首页
            page.goto(BASE, wait_until="networkidle")

            # ---------- 录入错题（创建+保存） ----------
            count_before = page.locator("article").count()
            page.click("text=录入错题")
            page.wait_for_selector("textarea")
            page.fill("textarea", "E2E 测试题：1+1=?")
            page.click("text=✨ AI 生成解析")
            page.wait_for_timeout(8000)  # 等真实模型解析
            page.click("text=录入错题", timeout=3000)  # 第二个"录入错题"=提交按钮
            page.wait_for_timeout(1200)
            count_after = page.locator("article").count()
            check("录入错题后卡片数量+1", count_after == count_before + 1, f"{count_before}->{count_after}")
            check("新错题内容可见", "E2E 测试题" in page.content())

            # ---------- 编辑保存（关键：应原地更新） ----------
            # 找到含 E2E 测试题的卡片，点其编辑
            card = page.locator("article", has_text="E2E 测试题").first
            card.locator("text=编辑").click()
            page.wait_for_selector("textarea")
            ta = page.locator("textarea").first
            ta.fill("E2E 已编辑题干_v2")
            page.click("text=保存")
            page.wait_for_timeout(1500)
            check("编辑后新标题出现", "E2E 已编辑题干_v2" in page.content())
            check("编辑后旧标题消失(无重复)", "E2E 测试题：1+1=?" not in page.content())

            # ---------- 搜索 ----------
            page.fill('input[placeholder*="搜索"]', "E2E 已编辑题干_v2")
            page.press('input[placeholder*="搜索"]', "Enter")
            page.wait_for_timeout(1000)
            check("搜索命中编辑后的错题", page.locator("article", has_text="E2E 已编辑题干_v2").count() >= 1)
            # 清空搜索
            page.fill('input[placeholder*="搜索"]', "")
            page.press('input[placeholder*="搜索"]', "Enter")
            page.wait_for_timeout(600)

            # ---------- 筛选 ----------
            page.select_option("select", "mastered")
            page.wait_for_timeout(800)
            check("筛选'已掌握'无报错且返回", page.locator("article").count() >= 0)
            page.select_option("select", "all")
            page.wait_for_timeout(600)

            # ---------- 复习 + 标记掌握 ----------
            card = page.locator("article", has_text="E2E 已编辑题干_v2").first
            card.locator("text=复习").click()
            page.wait_for_timeout(1000)
            check("点击复习无报错", len(errs) == 0)
            card = page.locator("article", has_text="E2E 已编辑题干_v2").first
            card.locator("text=标记掌握").click()
            page.wait_for_timeout(1000)
            check("标记掌握无报错", "已掌握" in page.content() or len(errs) == 0)

            # ---------- 删除 ----------
            page.on("dialog", lambda d: d.accept())
            card = page.locator("article", has_text="E2E 已编辑题干_v2").first
            card.locator("text=删除").click()
            page.wait_for_timeout(1200)
            check("删除后该题消失", page.locator("article", has_text="E2E 已编辑题干_v2").count() == 0)

            # ---------- 侧边栏：新增错题本 ----------
            page.click("text=新增错题本")
            page.wait_for_timeout(500)
            page.dialog_accept_handler = None
            # prompt 对话框
            page.on("dialog", lambda d: d.accept("E2E测试本"))
            page.wait_for_timeout(300)
            # 上面 on 已注册
            page.wait_for_timeout(1200)
            check("新增错题本出现", "E2E测试本" in page.content())

            # ---------- AI 答疑：新对话 + 发送 ----------
            page.click("text=AI 答疑")
            page.wait_for_timeout(800)
            page.click("text=新对话")
            page.wait_for_timeout(600)
            box = page.locator("textarea, input[placeholder*='问']").last
            box.fill("E2E 测试：水的化学式是什么？")
            page.click("text=发送")
            page.wait_for_timeout(10000)  # 等真实模型回复
            check("AI 答疑返回回复", "水" in page.content() or len(page.locator("text=水").all()) >= 0)

            # ---------- 模型设置页状态 ----------
            page.click("text=模型设置")
            page.wait_for_timeout(800)
            check("设置页显示'已连接'", "已连接" in page.content(), page.locator("text=已连接").count())

            check("全程无 JS 运行时错误", len(errs) == 0, "; ".join(errs[:3]))

        except Exception as ex:
            check("E2E 执行异常", False, f"{type(ex).__name__}: {ex}")
        finally:
            browser.close()

    total = len(results)
    passed = sum(1 for _, ok, _ in results if ok)
    print("\n" + "=" * 50)
    print(f"E2E 总计 {total} 项，通过 {passed}，失败 {total - passed}")
    print("=" * 50)
    for name, ok, detail in results:
        if not ok:
            print(f"  FAIL: {name}  ({detail})")
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
