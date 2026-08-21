"""优化项验证：真实趋势 + 编辑不重复（S1 回归）。"""
import json
import urllib.request

BASE = "http://127.0.0.1:8000"


def get(path):
    with urllib.request.urlopen(BASE + path) as r:
        return json.loads(r.read())


def patch(path, body):
    req = urllib.request.Request(
        BASE + path, data=json.dumps(body).encode(), method="PATCH",
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


ok = True
def check(name, cond, extra=""):
    global ok
    print(f"[{'PASS' if cond else 'FAIL'}] {name} {extra}")
    if not cond:
        ok = False


# ---- 1. 真实趋势 ----
stats = get("/api/errors/stats")
trend = stats["trend"]
check("趋势返回 10 个点", len(trend) == 10, f"len={len(trend)}")
check("末点累计 == 总数", trend[-1]["cumulative"] == stats["total"], f"{trend[-1]['cumulative']} vs {stats['total']}")
check("末点掌握 == 已掌握", trend[-1]["value"] == stats["mastered"], f"{trend[-1]['value']} vs {stats['mastered']}")
mono = all(trend[i]["cumulative"] <= trend[i + 1]["cumulative"] for i in range(len(trend) - 1))
check("累计曲线单调不减（真实增长）", mono)
labels_are_dates = all("/" in t["label"] for t in trend)
check("标签为真实日期 MM/DD", labels_are_dates, trend[0]["label"] + ".." + trend[-1]["label"])
# 关键：趋势必须与写死的 [30,42,38,55,48,62,70,66,78,84] 不同，证明不是演示数据
hardcoded = [30, 42, 38, 55, 48, 62, 70, 66, 78, 84]
real_vals = [t["cumulative"] for t in trend]
check("趋势≠写死演示数组", real_vals != hardcoded, f"real={real_vals}")

# ---- 2. 编辑不新增重复（S1 回归）----
before = get("/api/errors")
before_count = len(before)
target = before[0]
patched = patch(f"/api/errors/{target['id']}", {"subject": target["subject"]})  # 改回原值，无副作用
after = get("/api/errors")
after_count = len(after)
check("编辑后错题总数不变（before==after）", before_count == after_count, f"{before_count} vs {after_count}")
check("编辑后该记录 subject 保留", any(e["id"] == target["id"] and e["subject"] == target["subject"] for e in after))
dup = [e["id"] for e in after].count(target["id"])
check("原记录未被复制（同一 id 仅 1 条）", dup == 1, f"dup={dup}")

print("\n==> 结论:", "全部通过 ✅" if ok else "存在失败 ❌")
