#!/usr/bin/env python3
"""电商运营 Agent 系统启动脚本"""

import sys
import os

# 将项目根目录加入路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

import uvicorn
from config import API_HOST, API_PORT, API_WORKERS


def main():
    """启动 FastAPI 服务"""
    print("=" * 60)
    print("  🤖 电商运营 Agent 系统 v1.0")
    print("=" * 60)
    print(f"  📍 访问地址: http://{API_HOST}:{API_PORT}")
    print(f"  📍 API文档:  http://{API_HOST}:{API_PORT}/api/docs")
    print(f"  📍 数据看板: http://{API_HOST}:{API_PORT}")
    print("=" * 60)

    uvicorn.run(
        "api.main:app",
        host=API_HOST,
        port=API_PORT,
        workers=1,  # 开发模式单worker
        reload=False,
        log_level="info"
    )


if __name__ == "__main__":
    main()
