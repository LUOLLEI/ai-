"""全局配置：全部从环境变量读取，未配置时使用演示默认值。"""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # 从 backend/.env 加载密钥等环境变量

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("RECALL_DATA_DIR", BASE_DIR / "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

# ---- DeepSeek ----
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

# ---- SQLite ----
SQLITE_PATH = DATA_DIR / "recall.db"
SQLALCHEMY_URL = f"sqlite:///{SQLITE_PATH}"

# ---- ChromaDB ----
CHROMA_DIR = DATA_DIR / "chroma"
ERROR_COLLECTION = "error_records"

# ---- 演示模式 ----
DEMO_MODE = not bool(DEEPSEEK_API_KEY)
