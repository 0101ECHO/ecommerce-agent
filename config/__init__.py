"""电商运营 Agent 系统配置"""

import os
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
load_dotenv(Path(__file__).parent / "settings.env")

# 项目根目录
BASE_DIR = Path(__file__).parent.parent

# LLM 配置
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))

# 向量数据库配置
CHROMA_PERSIST_DIR = str(BASE_DIR / os.getenv("CHROMA_PERSIST_DIR", "data/chroma_db"))
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
CHROMA_COLLECTION_NAME = os.getenv("CHROMA_COLLECTION_NAME", "ecommerce_knowledge")

# 数据库配置
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR}/data/ecommerce.db")

# Redis 配置
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# 电商平台 API 配置
TAOBAO_APP_KEY = os.getenv("TAOBAO_APP_KEY", "")
TAOBAO_APP_SECRET = os.getenv("TAOBAO_APP_SECRET", "")
JD_APP_KEY = os.getenv("JD_APP_KEY", "")
JD_APP_SECRET = os.getenv("JD_APP_SECRET", "")

# FastAPI 配置
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))
API_WORKERS = int(os.getenv("API_WORKERS", "4"))

# 日志配置
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_DIR = str(BASE_DIR / os.getenv("LOG_DIR", "logs"))

# 数据目录
DATA_DIR = BASE_DIR / "data"
KNOWLEDGE_DIR = DATA_DIR / "knowledge"
SAMPLES_DIR = DATA_DIR / "samples"

# 确保关键目录存在
for d in [CHROMA_PERSIST_DIR, LOG_DIR, str(DATA_DIR), str(KNOWLEDGE_DIR), str(SAMPLES_DIR)]:
    Path(d).mkdir(parents=True, exist_ok=True)
