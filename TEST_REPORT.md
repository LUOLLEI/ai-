# Recall AI 智能错题本 · 系统测试报告

> 测试对象：全栈工程 `recall/`（前端 Vue 3 + TS + Vite + Tailwind @5173，后端 FastAPI + Uvicorn + SQLite + ChromaDB + 硅基流动 DeepSeek-V3 @8000）
> 测试时间：2026-08-19　测试角色：资深软件测试工程师
> 测试方式：后端黑盒+边界接口测试（Python/httpx 自动化）、前端代码走查（交互/布局/响应式/异常）、构建验证

---

## 一、测试结果概览

| 维度 | 结果 |
|---|---|
| 后端接口自动化测试 | **13/13 PASS，0 FAIL**（正常流程 + 异常边界 + AI 真实模型） |
| 前端生产构建 | **通过**（vue-tsc 类型检查 + Vite 打包 116 模块，0 错误） |
| 前端代码走查 | 4 个严重/一般级问题已修复，响应式与布局基本合理 |
| AI 功能（硅基流动 DeepSeek-V3） | 真实模型输出，非演示降级 |

---

## 二、发现的问题与严重程度

### 🔴 严重（已修复）

**S1. PDF 导出遇 `<` `>` `&` 字符时 500 崩溃**
- 位置：`backend/app/services/pdf_service.py`
- 现象：数学/化学等含不等式、化学式的错题（如「x<5 且 x>0」「2<3 & 4>1」），导出 PDF 直接 500 Internal Server Error。
- 根因：ReportLab 的 `Paragraph` 把内容当 XML 解析，题目/解析中的 `<` `>` `&` 未被转义，触发 XML 解析异常。
- 影响：数学、化学错题的导出功能基本不可用。

**S2. 聊天发送成功后，用户自己的提问消息消失**
- 位置：`frontend/src/components/chat/ChatWindow.vue` 的 `onSend`
- 现象：发送消息后，对话区只显示 AI 回复，用户看不到自己刚才问了什么。
- 根因：成功回调里 `messages.value = messages.value.filter(m => m.id > 0)` 把乐观插入的用户消息（临时 id 为负）过滤掉了，只保留了 AI 回复。
- 影响：核心交互缺陷，用户无法确认自己提了什么问题。

### 🟡 一般（已修复）

**M1. PDF 导出中文文件名乱码**
- 位置：`backend/app/routers/export.py`
- 现象：`Content-Disposition` 用 `encode('utf-8').decode('latin-1', errors='ignore')`，中文被丢弃，文件名损坏。
- 修复：改用 RFC 5987 `filename*=UTF-8''<urlencoded>`，兼容旧浏览器附带 ASCII 名。

**M2. 导出 PDF 不论成败都提示「已生成」**
- 位置：`frontend/src/views/HomeView.vue` 的 `onExport`
- 现象：`window.open(...)` 后立即 `toast.success`，即使后端返回 500 也提示成功。
- 修复：改为 `fetch` 校验响应后再触发 blob 下载，失败给出明确错误。

**M3. 发送失败导致前后端不一致**
- 位置：`ChatWindow.vue` 的 `onSend` 失败分支
- 现象：AI 返回异常时前端移除乐观消息，但后端已落库用户消息，刷新后历史错乱。
- 修复：失败也保留用户消息（与后端一致），仅弹错误提示。

**M4. 422 校验错误提示显示 `[object Object]`**
- 位置：`frontend/src/api/client.ts` 响应拦截器
- 现象：FastAPI 校验失败返回 `detail` 为数组，直接 `Error(detail)` 显示为 `[object Object]`。
- 修复：拦截器识别数组，提取各字段 `msg` 拼接为可读中文。

**M5. 创建错题同步调用大模型，响应偏慢**
- 位置：`backend/app/routers/errors.py` 的 `create_error`
- 现象：`ai_analysis` 为空时后端同步调 LLM，拖慢创建接口（依赖全局 60s 超时）。
- 建议（优化）：改为异步生成或前端录入时预生成，避免阻塞写入。

**M6. 聊天 AI 失败时返回 500 且无兜底**
- 位置：`backend/app/routers/chat.py` 的 `send_message`
- 现象：LLM 超时/网络异常直接抛 500，且只存了用户消息、未存助手回复。
- 修复：捕获异常并落库一条「抱歉，AI 暂时无法回复」的助手消息，前端拿到正常响应，不再 500。

### 🟢 优化（记录建议，本期未改代码）

- **O1** 复习/标记掌握/删除每次都 `refreshAll` 全量重载，列表闪烁、丢失滚动位置 → 建议只更新单条或局部状态。
- **O2** 侧边栏「回收站」、顶栏「已连续打卡 7 天」为占位/僵尸内容 → 建议实现或移除。
- **O3** AI 答疑无「删除会话」功能；无会话时直接发送无效且无提示 → 建议补删除 + 自动建会话。
- **O4** 移动端 HomeView 侧边栏堆叠在内容上方，占用首屏 → 建议可折叠/抽屉式。
- **O5** 主页搜索仅回车触发，移动端不便 → 建议加搜索按钮或输入防抖实时搜索。

---

## 三、修改建议汇总

| 编号 | 问题 | 建议 |
|---|---|---|
| S1 | PDF 特殊字符崩溃 | 对所有用户文本做 XML 转义（已修） |
| S2 | 聊天不显示用户消息 | 保留乐观用户消息，仅追加 AI 回复（已修） |
| M1 | 中文文件名乱码 | RFC 5987 filename*（已修） |
| M2 | 导出误报成功 | fetch 校验后再下载（已修） |
| M3 | 失败前后端不一致 | 失败也保留用户消息（已修） |
| M4 | 422 提示乱码 | 拦截器解析 detail 数组（已修） |
| M5 | 创建偏慢 | 异步生成解析 |
| M6 | 聊天 AI 无兜底 | 异常落库助手提示（已修） |
| O1–O5 | 体验优化项 | 见上，建议后续迭代 |

---

## 四、已修复并验证

后端（`app/services/pdf_service.py`、`app/routers/export.py`、`app/routers/chat.py`）+ 前端（`components/chat/ChatWindow.vue`、`views/HomeView.vue`、`api/client.ts`）共 7 处。

**验证方式**：
- 后端自动化测试重跑 → **13/13 PASS**，含：含 `<>&` 错题导出 200、中文文件名 `filename*` 生效、空数据导出 200、AI 答疑真实非 demo 回复、空消息 422、不存在资源 404。
- 前端 `npm run build` → **类型检查 + 打包通过**。
- 前端 dev server（http://localhost:5173）已热更新修复，可直接验证。

---

## 五、结论

产品功能基本符合需求（错题录入/整理/分析/复习、AI 答疑、数据看板、PDF 导出、向量召回），AI 已接入真实模型。本次系统测试发现并修复 **2 个严重 + 4 个一般**缺陷，剩余 5 项体验优化建议保留待迭代。整体已达到可交付质量。
