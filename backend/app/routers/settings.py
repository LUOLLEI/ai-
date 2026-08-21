"""模型供应商设置：GET 读取（脱敏）、PUT 更新并热重载、POST 测试连通性。"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from .. import runtime_settings

router = APIRouter(prefix="/api/settings", tags=["settings"])


class SettingsUpdate(BaseModel):
    model: str | None = None
    base_url: str | None = None
    api_key: str | None = None


def _public(s: dict) -> dict:
    return {
        "model": s["model"],
        "base_url": s["base_url"],
        "api_key_masked": runtime_settings.mask_key(s["api_key"]),
        "configured": bool(s["api_key"]),
    }


@router.get("")
def get_settings():
    return _public(runtime_settings.get_settings())


@router.put("")
def update_settings(payload: SettingsUpdate):
    if payload.model is None and payload.base_url is None and payload.api_key is None:
        raise HTTPException(status_code=400, detail="没有提供任何要更新的字段")

    s = runtime_settings.save_settings(payload.model, payload.base_url, payload.api_key)

    # 通知 LLM 服务重新加载配置（即时生效，无需重启后端）
    from ..services.llm import llm_service

    llm_service.reload()

    return _public(s)


@router.post("/test")
def test_settings():
    """用当前配置做一次最小请求，验证 Key 与 Base URL 是否可用。"""
    from ..services.llm import llm_service

    return llm_service.ping()
