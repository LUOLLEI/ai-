"""LLM 服务：AI 错题解析 + 答疑 + OCR 结构化。

配置来自 runtime_settings（可在「模型设置」页热更新，无需重启）。
未配置 API Key 时自动进入演示模式（demo=True），返回规则模板，保证前端全流程可跑通。
"""
import json
import logging
import re
from typing import Optional

import httpx

logger = logging.getLogger(__name__)

from ..runtime_settings import get_settings

_SYSTEM_ANALYZE = (
    "你是一名资深中学教师。请为学生的错题输出【AI解析】与【知识点】。"
    "要求：解析步骤清晰、给出最终答案；知识点精炼到 2-8 个字。"
    '严格输出 JSON，格式：{"ai_analysis": "...", "knowledge_point": "..."}，不要输出其他内容。'
)

_SYSTEM_CHAT = (
    "你是一名耐心的中学辅导老师。回答要分步骤、通俗易懂，"
    "最后给出一个小提示。若提供了相关错题，优先结合错题讲解。"
)


class LLMService:
    """OpenAI 兼容网关封装，配置可运行时热重载。"""

    def __init__(self) -> None:
        self._client: Optional[httpx.Client] = None
        self.reload()

    # ---------------- 热重载 ----------------

    def reload(self) -> None:
        """从运行时配置重建客户端。"""
        s = get_settings()
        self.api_key = s["api_key"]
        self.base_url = s["base_url"].rstrip("/")
        self.model = s["model"]
        self.demo = not bool(self.api_key)
        if self._client is not None:
            try:
                self._client.close()
            except Exception:
                pass
        self._client = httpx.Client(
            base_url=self.base_url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            timeout=60,
        )
        logger.info("LLM 配置已重载：model=%s base=%s demo=%s", self.model, self.base_url, self.demo)

    # ---------------- 连通性测试 ----------------

    def ping(self) -> dict:
        """用当前配置做一次最小请求，验证 Key / Base URL 是否可用。"""
        if not self.api_key:
            return {"ok": False, "message": "尚未配置 API Key"}
        try:
            r = self._client.post(
                "/chat/completions",
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": "ping"}],
                    "max_tokens": 5,
                },
            )
            r.raise_for_status()
            return {"ok": True, "message": f"连接成功 · 模型 {self.model}"}
        except httpx.HTTPStatusError as e:
            code = e.response.status_code
            if code in (401, 403):
                return {"ok": False, "message": f"鉴权失败（HTTP {code}）：API Key 无效"}
            return {"ok": False, "message": f"网关返回错误 HTTP {code}"}
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "message": f"连接失败：{str(e)[:160]}"}

    # ---------------- 对外能力 ----------------

    def analyze_error(self, question: str, subject: str = "数学") -> dict:
        """生成错题 AI 解析，返回 {ai_analysis, knowledge_point, demo}。"""
        if self.demo:
            return self._demo_analyze(question, subject)

        try:
            resp = self._chat_json(
                [{"role": "system", "content": _SYSTEM_ANALYZE}]
                + [{"role": "user", "content": f"学科：{subject}\n题目：{question}"}]
            )
        except httpx.HTTPStatusError as e:
            if e.response.status_code in (401, 403):
                logger.warning("供应商鉴权失败（key 无效），降级到演示解析")
                return self._demo_analyze(question, subject)
            raise
        try:
            data = json.loads(resp)
            return {
                "ai_analysis": data.get("ai_analysis", resp),
                "knowledge_point": data.get("knowledge_point", "综合"),
                "demo": False,
            }
        except json.JSONDecodeError:
            return {"ai_analysis": resp, "knowledge_point": "综合", "demo": False}

    def chat(self, history: list[dict], related_errors: Optional[str] = None) -> dict:
        """答疑：history 为 [{"role","content"}]，返回 {reply, demo}。"""
        if self.demo:
            return {"reply": self._demo_reply(history[-1]["content"]), "demo": True}

        messages = [{"role": "system", "content": _SYSTEM_CHAT}]
        if related_errors:
            messages.append(
                {
                    "role": "system",
                    "content": f"以下是学生错题本中的相关错题，请结合讲解：\n{related_errors}",
                }
            )
        messages.extend(history[-12:])  # 只带最近 12 条，控制上下文
        try:
            reply = self._chat_text(messages)
        except httpx.HTTPStatusError as e:
            if e.response.status_code in (401, 403):
                logger.warning("供应商鉴权失败（key 无效），降级到演示回复")
                return {"reply": self._demo_reply(history[-1]["content"]), "demo": True}
            raise
        return {"reply": reply, "demo": False}

    def structure_ocr(self, raw_text: str) -> dict:
        """把 OCR 原始文本结构化（题目/解析/学科/知识点）。"""
        if self.demo:
            return {
                "question": raw_text.strip()[:500],
                "subject": "数学",
                "knowledge_point": "待确认",
                "ai_analysis": "",
            }
        try:
            resp = self._chat_json(
                [
                    {
                        "role": "system",
                        "content": (
                            "你是 OCR 后处理助手。把识别文本整理为：question（完整题目）、"
                            "subject（学科）、knowledge_point（知识点）、ai_analysis（AI解析，可为空）。"
                            '严格输出 JSON：{"question": "...", "subject": "...", "knowledge_point": "...", "ai_analysis": "..."}'
                        ),
                    },
                    {"role": "user", "content": raw_text},
                ]
            )
        except httpx.HTTPStatusError as e:
            if e.response.status_code in (401, 403):
                logger.warning("供应商鉴权失败（key 无效），OCR 结构化降级")
                return {
                    "question": raw_text.strip()[:500],
                    "subject": "数学",
                    "knowledge_point": "待确认",
                    "ai_analysis": "",
                }
            raise
        try:
            return json.loads(resp)
        except json.JSONDecodeError:
            return {
                "question": raw_text.strip()[:500],
                "subject": "数学",
                "knowledge_point": "待确认",
                "ai_analysis": "",
            }

    # ---------------- 底层 ----------------

    def _chat_text(self, messages: list[dict]) -> str:
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.4,
            "max_tokens": 1200,
        }
        r = self._client.post("/chat/completions", json=payload)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]

    def _chat_json(self, messages: list[dict]) -> str:
        text = self._chat_text(messages)
        m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)
        return m.group(1) if m else text

    # ---------------- 演示模式 ----------------

    @staticmethod
    def _demo_analyze(question: str, subject: str) -> dict:
        kp = "函数单调性" if "单调" in question else "综合应用"
        return {
            "ai_analysis": (
                f"【演示解析 · 未配置模型供应商 Key】\n"
                f"① 明确已知条件：题目属于「{subject}」，核心考点为「{kp}」。\n"
                f"② 选择方法：根据题型特征选用对应的公式或定理逐步推导。\n"
                f"③ 代入计算并检验结果是否满足题意。\n"
                f"④ 最后用一句话总结解题通法，形成可迁移的思路。\n"
                f"题目原文：{question[:120]}{'…' if len(question) > 120 else ''}"
            ),
            "knowledge_point": kp,
            "demo": True,
        }

    @staticmethod
    def _demo_reply(question: str) -> str:
        return (
            "【演示回复 · 未配置模型供应商 Key】\n"
            "解题思路分三步：\n"
            "1. 先圈出题目中的已知条件与求解目标；\n"
            "2. 联想对应考点的方法（公式 / 定理 / 模型）；\n"
            "3. 分步代入计算，最后反向检验。\n"
            f"\n你的问题：「{question[:80]}」\n"
            "💡 在「模型设置」中配置 API Key 后即可获得真正的 AI 解析。"
        )


llm_service = LLMService()
