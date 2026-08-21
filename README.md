# Recall · AI 智能错题本

> 面向学生与自学者的 AI 智能错题管理平台：**拍照 / OCR 录入 → AI 自动解析 → 分类归档 → 间隔复习 → 数据看板 → PDF 导出**。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 一、项目简介

**Recall**（取「回忆 / 复习」之意）是一个开源的全栈 AI 错题本 Web 应用。它帮助学生把做错的题目系统化地沉淀下来，并通过大语言模型（DeepSeek）提供题目解析与答疑；再辅以**相似题向量召回**、**掌握度数据看板**与 **PDF 导出**，形成「录入 → 理解 → 复习 → 复盘」的学习闭环。

核心理念：错题不是「记下来就完了」，而是要在合适的时间被再次想起、被真正搞懂。Recall 用 AI 降低录入与理解成本，用数据看板把复习变成一件「看得见进度」的事。

---

## 二、特性列表

- 📚 **错题管理**：多错题本分类、关键字搜索、按学科 / 掌握状态筛选、编辑、删除、标记掌握、间隔复习计数
- 🤖 **AI 智能解析**：基于 DeepSeek 自动生成题目解析，并写入向量库供相似题召回
- 💬 **AI 答疑**：多轮会话式问答，自动检索向量库中的相似错题作为上下文，回答更贴合你的错题
- 📊 **数据看板**：基于**真实数据**的掌握趋势（近 10 周「累计收录 / 累计掌握」双折线），而非演示占位
- 📄 **PDF 导出**：ReportLab 生成中文错题集 PDF，按错题本导出，含题目 + 解析 + 掌握状态
- 📷 **OCR 录入**：PaddleOCR 识别题目图片并结构化（题目 / 解析 / 学科 / 知识点）；未安装时自动降级为演示文本
- ⚙️ **模型供应商设置**：可视化配置模型名 / API Key / Base URL，运行时**热重载**，无需重启服务
- 📱 **响应式设计**：移动端抽屉式侧边栏，桌面端内联导航，适配手机与桌面

---

## 三、技术栈

| 层 | 技术 |
|---|---|
| 前端 | Vue 3 + TypeScript + Vite + Tailwind CSS + Pinia + Vue Router + Axios |
| 后端 | FastAPI + Uvicorn |
| 数据库 | SQLite（SQLAlchemy ORM，零运维、开箱即用） |
| 向量库 | ChromaDB（相似错题检索 / 答疑上下文召回） |
| 大模型 | DeepSeek（经 siliconflow / DeepSeek 官方网关调用） |
| OCR | PaddleOCR（可选，依赖较重，缺失时降级） |
| PDF | ReportLab（中英文字体支持） |

---

## 四、目录结构

```
recall/
├── backend/
│   ├── requirements.txt        # Python 依赖
│   ├── app/
│   │   ├── main.py             # FastAPI 入口（CORS / 路由注册 / 建表 / 示例数据）
│   │   ├── config.py           # 环境变量配置
│   │   ├── database.py         # SQLite + SQLAlchemy 会话
│   │   ├── models.py           # ORM 模型
│   │   ├── schemas.py          # Pydantic Schema（含 StatOut / TrendPoint）
│   │   ├── runtime_settings.py  # 运行时读写 .env（模型供应商热重载）
│   │   ├── routers/            # 业务路由
│   │   │   ├── errors.py       # 错题 CRUD / 复习 / 统计（真实趋势）
│   │   │   ├── books.py        # 错题本
│   │   │   ├── chat.py         # AI 答疑会话
│   │   │   ├── ocr.py          # 图片上传识别
│   │   │   ├── export.py       # PDF 导出
│   │   │   └── settings.py     # 模型供应商设置 / 连接测试
│   │   └── services/
│   │       ├── llm.py          # 大模型调用（401 自动降级 mock）
│   │       ├── vector.py       # ChromaDB
│   │       ├── ocr_service.py  # PaddleOCR（缺失降级）
│   │       └── pdf_service.py  # ReportLab
│   └── data/                   # SQLite / Chroma 数据目录（自动生成，已 gitignore）
└── frontend/
    ├── vite.config.ts          # @ 别名 + /api 代理 → :8000
    ├── tailwind.config.js      # 极简蓝调色板
    └── src/
        ├── api/                # axios 接口封装（baseURL=/api）
        ├── stores/             # Pinia（errors / chat / settings）
        ├── router/             # hash 模式路由（兼容 file:// 与静态托管）
        ├── components/         # layout / error / chat / common
        └── views/             # Home / AiChat / Dashboard / Help / Settings
```

---

## 五、安装步骤

### 前置要求

- **Python** ≥ 3.11
- **Node.js** ≥ 18（推荐 20 LTS）
- 一个可用的 **DeepSeek / SiliconFlow** API Key（不配置也能以演示模式运行）

### 1. 克隆仓库

```bash
git clone https://github.com/LUOLLEI/ai-.git
cd ai-recall
```

> 若你使用的仓库名不同，请把 `ai-recall` 替换为实际仓库名。

### 2. 启动后端

```bash
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt

# （可选）配置模型供应商，也可在网页「模型设置」页填写
cp .env.example .env        # 若不存在，请手动创建，见「配置说明」
# 编辑 .env，填入 API_KEY 等

uvicorn app.main:app --reload --port 8000
```

- API 文档（Swagger）：http://localhost:8000/docs
- 健康检查：http://localhost:8000/api/health

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev        # 开发服务器，默认 http://localhost:5173
                   # 已配置 /api 代理到后端 :8000
```

打开 http://localhost:5173 即可使用。生产构建：`npm run build`（产物在 `dist/`）。

### 4. OCR（可选）

```bash
# PaddleOCR 依赖较重，按需安装；未安装时系统自动降级为演示文本
pip install paddlepaddle paddleocr
```

---

## 六、配置说明

### 方式一：环境变量（`.env`）

后端通过 `python-dotenv` 读取项目根目录下的 `.env`：

| 变量 | 默认值 | 说明 |
|---|---|---|
| `MODEL_PROVIDER` | `siliconflow` | 模型供应商：`siliconflow` 或 `deepseek` |
| `MODEL_NAME` | `deepseek-ai/DeepSeek-V3` | 模型名（SiliconFlow 用 `deepseek-ai/DeepSeek-V3`） |
| `API_KEY` | 空 | 供应商 API Key；为空时 AI 走演示模式 |
| `BASE_URL` | `https://api.siliconflow.cn/v1` | 供应商网关地址 |
| `RECALL_DATA_DIR` | `./data` | SQLite / Chroma 数据目录 |

> 使用 **SiliconFlow（硅基流动）** 时：
> `MODEL_PROVIDER=siliconflow`、`BASE_URL=https://api.siliconflow.cn/v1`、
> `MODEL_NAME=deepseek-ai/DeepSeek-V3`、`API_KEY=sk-你的密钥`。

### 方式二：网页「模型设置」页（推荐）

在左侧导航点击 **模型设置**，填写「模型名称 / API / Base URL / API Key」后点击「保存并测试连接」。配置会被写入 `.env` 并**热重载**，无需重启后端。

```http
GET  /api/settings          # 读取当前配置（API Key 脱敏返回）
PUT  /api/settings          # 更新配置并热重载
POST /api/settings/test     # 测试连接是否可用
```

---

## 七、代码示例

### 前端：调用错题接口（Axios）

```ts
// src/api/index.ts 已封装 baseURL=/api
import api from '@/api'

// 获取错题列表（支持按错题本 / 关键字 / 掌握状态筛选）
const list = await api.fetchErrors({ book: 1, q: '函数', mastered: false })

// 新增一条错题
await api.createError({
  book_id: 1,
  subject: '数学',
  knowledge_point: '函数单调性',
  question: '求 f(x)=x³-3x²+2 的单调递增区间',
})

// 标记掌握 / 复习 / 编辑（编辑使用 updateError，不会新建重复记录）
await api.updateError(id, { mastered: true })
await api.reviewError(id)
```

### 后端：统计接口（返回基于真实 `created_at` 的趋势）

```python
# backend/app/routers/errors.py
@router.get("/stats", response_model=StatOut)
def stats(db: Session = Depends(get_db)):
    total = db.scalar(select(func.count(ErrorRecord.id))) or 0
    mastered = db.scalar(
        select(func.count(ErrorRecord.id)).where(ErrorRecord.mastered.is_(True))
    ) or 0
    # trend: 近 10 周累计收录 / 累计掌握，真实派生自 created_at
    trend = _build_trend(db.scalars(select(ErrorRecord)).all())
    return StatOut(
        total=total,
        pending=total - mastered,
        mastered=mastered,
        mastery_rate=round(mastered / total * 100, 1) if total else 0.0,
        by_subject=by_subject,
        trend=trend,
    )
```

### 启动大模型服务（FastAPI）

```python
# backend/app/main.py
from fastapi import FastAPI
from .routers import errors, books, chat, ocr, export, settings

app = FastAPI(title="Recall Backend")
# ... CORS、路由注册、建表、示例数据
```

---

## 八、贡献指引

欢迎贡献！无论是 bug 修复、新功能还是文档改进。

1. **Fork** 本仓库到你的账户
2. 从 `main` 切出特性分支：`git checkout -b feat/your-feature`
3. 提交清晰的变更：`git commit -m "feat: 新增 XX 能力"`
4. 推送分支并发起 **Pull Request**
5. 在 PR 中说明：改动动机、测试方式、是否破坏兼容

**代码规范**
- 前端：`npm run build` 须通过 `vue-tsc` 类型检查；组件使用 `<script setup>` + Composition API
- 后端：遵循 PEP 8；新增接口请在 `routers/` 下拆分并在 `main.py` 注册
- 提交前请本地跑通：后端健康检查 `/api/health`、前端 `npm run dev` 冒烟

**提 Issue**：发现 bug 或想要新功能，请先搜索是否已有相关 issue，再新建并附上复现步骤 / 截图。

---

## 九、许可证

本项目基于 **MIT License** 开源。你可以自由使用、修改、分发，但需保留版权声明。

详见 [LICENSE](LICENSE) 文件。

```
MIT License
Copyright (c) 2026 Recall contributors
```

---

## 十、云端部署（腾讯云 CloudBase）

Recall 已部署至腾讯云 CloudBase，可直接访问：

| 服务 | 地址 |
|------|------|
| 前端（网站） | https://recall-frontend-lll-d6gqexpfha6475f55.webapps.tcloudbase.com |
| 后端 API | https://recall-backend-300404-8-1472329916.sh.run.tcloudbase.com |

**部署架构**
- 前端：Vite 构建产物 → CloudBase 静态托管（独立子域名）；通过 `VITE_API_BASE` 环境变量指向后端 `/api` 前缀，已配置 CORS 跨域放行。
- 后端：Docker 容器（FastAPI + Uvicorn，监听 `$PORT`）→ CloudBase 云托管（CloudRun）；模型密钥经环境变量 `DEEPSEEK_API_KEY` / `DEEPSEEK_BASE_URL` / `DEEPSEEK_MODEL` 注入，不进代码仓库。

**注意事项**
- 容器内的 SQLite / ChromaDB 数据目录在实例重启后会被重置（演示数据会自动重新播种）；如需持久化，请改用 CloudBase MySQL / PostgreSQL。
- 在线「模型设置」页同样可热更新供应商配置。

---

## 十一、路线图

- [ ] 多用户 / 账号体系
- [ ] 微信小程序端
- [ ] 错题图片批量 OCR 与去重
- [ ] 基于遗忘曲线的个性化复习提醒
- [ ] 导出 Markdown / Anki 格式

---

<p align="center">Made with ⚡ for better recall.</p>
