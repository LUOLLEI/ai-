"""运行时模型供应商配置：从 .env 读取 / 写回，并支持热重载。

前端「模型设置」页通过 /api/settings 读写这里的配置。
配置项：DEEPSEEK_MODEL / DEEPSEEK_BASE_URL / DEEPSEEK_API_KEY
（变量名沿用历史，但已支持任意 OpenAI 兼容网关，如硅基流动、DeepSeek 官方等）。
"""
import os
from pathlib import Path

from dotenv import load_dotenv, set_key

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-chat"


def get_settings() -> dict:
    """读取当前生效的供应商配置。"""
    load_dotenv(ENV_PATH, override=False)  # 确保进程内环境变量是最新的
    return {
        "model": os.getenv("DEEPSEEK_MODEL", DEFAULT_MODEL),
        "base_url": os.getenv("DEEPSEEK_BASE_URL", DEFAULT_BASE_URL),
        "api_key": os.getenv("DEEPSEEK_API_KEY", ""),
    }


def mask_key(key: str) -> str:
    """对 API Key 脱敏，仅保留首尾，避免明文回传前端。"""
    if not key:
        return ""
    if len(key) <= 8:
        return "****"
    return key[:4] + "*" * (len(key) - 8) + key[-4:]


def save_settings(
    model: str | None, base_url: str | None, api_key: str | None
) -> dict:
    """把变更写回 .env，并重新加载到进程环境变量，返回最新配置。"""
    model = (model or "").strip()
    base_url = (base_url or "").strip()
    api_key = (api_key or "").strip()

    if model:
        set_key(str(ENV_PATH), "DEEPSEEK_MODEL", model)
    if base_url:
        base_url = base_url.rstrip("/")  # 去掉结尾斜杠，保证与 /chat/completions 拼接正确
        set_key(str(ENV_PATH), "DEEPSEEK_BASE_URL", base_url)
    if api_key:
        set_key(str(ENV_PATH), "DEEPSEEK_API_KEY", api_key)

    load_dotenv(ENV_PATH, override=True)  # 覆盖进程内旧值
    return get_settings()
