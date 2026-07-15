"""电商运营 Agent 系统 - FastAPI 后端主入口"""

import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from agents.selection import SelectionAgent, analyze_category, monitor_competitors, research_market, recommend_products
from agents.pricing import PricingAgent, cost_based_pricing, competitor_reference_pricing, dynamic_pricing_strategy, optimize_profit
from agents.marketing import MarketingAgent, generate_copywriting, plan_promotion, analyze_audience, suggest_ab_test
from modules.rag.engine import RAGEngine
from modules.rag.knowledge_loader import KnowledgeLoader
from modules.dashboard.dashboard_engine import DashboardEngine
from modules.mcp.mcp_connector import MCPConnector

from config import API_HOST, API_PORT, LOG_DIR, KNOWLEDGE_DIR, CHROMA_PERSIST_DIR, EMBEDDING_MODEL

# ==================== 日志配置 ====================

Path(LOG_DIR).mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(f"{LOG_DIR}/app.log", encoding="utf-8")
    ]
)
logger = logging.getLogger(__name__)

# ==================== FastAPI 应用 ====================

app = FastAPI(
    title="电商运营 Agent 系统",
    description="AI驱动的电商选品、定价、营销智能决策平台",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件
frontend_dir = Path(__file__).parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_dir / "static")), name="static")

# ==================== 核心组件初始化 ====================

# 知识库
rag_engine = RAGEngine(persist_dir=CHROMA_PERSIST_DIR, embedding_model=EMBEDDING_MODEL)
knowledge_loader = KnowledgeLoader(str(KNOWLEDGE_DIR))

# 数据看板
dashboard = DashboardEngine()

# MCP 连接器
mcp_connector = MCPConnector()

# 加载默认知识
try:
    default_docs = knowledge_loader.load_default_knowledge()
    rag_engine.initialize()
    rag_engine.add_documents(default_docs)
    logger.info(f"知识库初始化完成，加载 {len(default_docs)} 篇默认文档")
except Exception as e:
    logger.error(f"知识库初始化失败: {e}")

# Agent 初始化（延迟，需要LLM时才创建）
selection_agent = None
pricing_agent = None
marketing_agent = None

def get_or_create_selection_agent() -> SelectionAgent:
    global selection_agent
    if selection_agent is None:
        try:
            from langchain_openai import ChatOpenAI
            from config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, LLM_TEMPERATURE
            llm = ChatOpenAI(
                model=LLM_MODEL,
                api_key=LLM_API_KEY,
                base_url=LLM_BASE_URL,
                temperature=LLM_TEMPERATURE
            )
            selection_agent = SelectionAgent(llm=llm)
        except Exception as e:
            logger.warning(f"LLM初始化失败，使用无LLM模式: {e}")
            selection_agent = SelectionAgent(llm=None)
    return selection_agent

def get_or_create_pricing_agent() -> PricingAgent:
    global pricing_agent
    if pricing_agent is None:
        try:
            from langchain_openai import ChatOpenAI
            from config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, LLM_TEMPERATURE
            llm = ChatOpenAI(
                model=LLM_MODEL,
                api_key=LLM_API_KEY,
                base_url=LLM_BASE_URL,
                temperature=LLM_TEMPERATURE
            )
            pricing_agent = PricingAgent(llm=llm)
        except Exception as e:
            logger.warning(f"LLM初始化失败，使用无LLM模式: {e}")
            pricing_agent = PricingAgent(llm=None)
    return pricing_agent

def get_or_create_marketing_agent() -> MarketingAgent:
    global marketing_agent
    if marketing_agent is None:
        try:
            from langchain_openai import ChatOpenAI
            from config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, LLM_TEMPERATURE
            llm = ChatOpenAI(
                model=LLM_MODEL,
                api_key=LLM_API_KEY,
                base_url=LLM_BASE_URL,
                temperature=LLM_TEMPERATURE
            )
            marketing_agent = MarketingAgent(llm=llm)
        except Exception as e:
            logger.warning(f"LLM初始化失败，使用无LLM模式: {e}")
            marketing_agent = MarketingAgent(llm=None)
    return marketing_agent


# ==================== API 路由 ====================

# ---------- 系统管理 ----------

@app.get("/", response_class=HTMLResponse, tags=["系统"])
async def index():
    """首页 - 数据看板"""
    html_path = frontend_dir / "templates" / "index.html"
    if html_path.exists():
        return HTMLResponse(content=html_path.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>电商运营 Agent 系统</h1><p>前端文件未找到，请访问 /api/docs 使用API</p>")

@app.get("/api/health", tags=["系统"])
async def health_check():
    """系统健康检查"""
    return {
        "status": "运行中",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "knowledge_base": "已初始化" if rag_engine._initialized else "未初始化",
            "dashboard": "正常",
            "mcp_connector": "正常"
        }
    }


# ---------- 选品 Agent ----------

@app.post("/api/agent/selection", tags=["选品Agent"])
async def run_selection_agent(query: str):
    """运行选品Agent（LLM驱动）"""
    agent = get_or_create_selection_agent()
    result = agent.run(query)
    dashboard.add_agent_log("选品Agent", query, result)
    return {"query": query, "result": result, "timestamp": datetime.now().isoformat()}

@app.get("/api/agent/selection/quick", tags=["选品Agent"])
async def quick_selection(category: str = Query(default="美妆护肤", description="品类名称")):
    """快速选品推荐（不经过LLM，直接调用工具链）"""
    agent = get_or_create_selection_agent()
    result = agent.quick_recommend(category)
    dashboard.add_agent_log("选品Agent(快速)", f"品类:{category}", json.dumps(result, ensure_ascii=False)[:200])
    return result

@app.get("/api/selection/category_analysis", tags=["选品工具"])
async def category_analysis_api(category: str, time_range: str = "30d"):
    """品类趋势分析"""
    import json
    return json.loads(analyze_category(category, time_range))

@app.get("/api/selection/competitor_monitor", tags=["选品工具"])
async def competitor_monitor_api(product_category: str, top_n: int = 10):
    """竞品监控"""
    import json
    return json.loads(monitor_competitors(product_category, top_n))

@app.get("/api/selection/market_research", tags=["选品工具"])
async def market_research_api(keyword: str, platform: str = "全网"):
    """市场调研"""
    import json
    return json.loads(research_market(keyword, platform))

@app.get("/api/selection/recommend", tags=["选品工具"])
async def recommend_products_api(category: str, budget_range: str = "50-200",
                                  target_audience: str = "25-35岁女性"):
    """选品推荐"""
    import json
    return json.loads(recommend_products(category, budget_range, target_audience))


# ---------- 定价 Agent ----------

@app.post("/api/agent/pricing", tags=["定价Agent"])
async def run_pricing_agent(query: str):
    """运行定价Agent（LLM驱动）"""
    agent = get_or_create_pricing_agent()
    result = agent.run(query)
    dashboard.add_agent_log("定价Agent", query, result)
    return {"query": query, "result": result, "timestamp": datetime.now().isoformat()}

@app.get("/api/agent/pricing/quick", tags=["定价Agent"])
async def quick_pricing(product_name: str, cost: float, category: str):
    """快速定价建议"""
    agent = get_or_create_pricing_agent()
    result = agent.quick_pricing(product_name, cost, category)
    dashboard.add_agent_log("定价Agent(快速)", f"{product_name}:{cost}", json.dumps(result, ensure_ascii=False)[:200])
    return result

@app.get("/api/pricing/cost_based", tags=["定价工具"])
async def cost_based_pricing_api(cost: float, target_margin: float = 0.30):
    """成本定价法"""
    import json
    return json.loads(cost_based_pricing(cost, target_margin))

@app.get("/api/pricing/competitor_reference", tags=["定价工具"])
async def competitor_reference_pricing_api(product_category: str, our_cost: float):
    """竞品参考定价"""
    import json
    return json.loads(competitor_reference_pricing(product_category, our_cost))

@app.get("/api/pricing/dynamic", tags=["定价工具"])
async def dynamic_pricing_api(current_price: float, inventory: int,
                                sales_velocity: float = 15.0, market_demand: str = "中"):
    """动态调价"""
    import json
    return json.loads(dynamic_pricing_strategy(current_price, inventory, sales_velocity, market_demand))

@app.get("/api/pricing/profit_optimize", tags=["定价工具"])
async def profit_optimize_api(product_name: str, cost: float, base_price: float,
                                estimated_daily_sales: int = 15):
    """利润优化"""
    import json
    return json.loads(optimize_profit(product_name, cost, base_price, estimated_daily_sales))


# ---------- 营销 Agent ----------

@app.post("/api/agent/marketing", tags=["营销Agent"])
async def run_marketing_agent(query: str):
    """运行营销Agent（LLM驱动）"""
    agent = get_or_create_marketing_agent()
    result = agent.run(query)
    dashboard.add_agent_log("营销Agent", query, result)
    return {"query": query, "result": result, "timestamp": datetime.now().isoformat()}

@app.get("/api/agent/marketing/quick", tags=["营销Agent"])
async def quick_marketing(product_name: str, category: str, selling_points: str):
    """快速营销方案"""
    agent = get_or_create_marketing_agent()
    result = agent.quick_marketing(product_name, category, selling_points)
    dashboard.add_agent_log("营销Agent(快速)", f"{product_name}:{category}", json.dumps(result, ensure_ascii=False)[:200])
    return result

@app.get("/api/marketing/copywriting", tags=["营销工具"])
async def generate_copywriting_api(product_name: str, selling_points: str,
                                     target_audience: str = "25-35岁都市女性",
                                     platform: str = "淘宝", style: str = "情感共鸣"):
    """生成电商文案"""
    import json
    return json.loads(generate_copywriting(product_name, selling_points, target_audience, platform, style))

@app.get("/api/marketing/promotion", tags=["营销工具"])
async def plan_promotion_api(product_name: str, budget: float = 5000,
                               duration_days: int = 7, promotion_type: str = "限时折扣"):
    """活动策划"""
    import json
    return json.loads(plan_promotion(product_name, budget, duration_days, promotion_type))

@app.get("/api/marketing/audience", tags=["营销工具"])
async def analyze_audience_api(product_category: str, price_range: str = "50-200"):
    """受众分析"""
    import json
    return json.loads(analyze_audience(product_category, price_range))

@app.get("/api/marketing/ab_test", tags=["营销工具"])
async def suggest_ab_test_api(product_name: str, test_dimension: str = "文案"):
    """A/B测试建议"""
    import json
    return json.loads(suggest_ab_test(product_name, test_dimension))


# ---------- 知识库 ----------

@app.get("/api/knowledge/stats", tags=["知识库"])
async def knowledge_stats():
    """知识库统计"""
    return rag_engine.get_stats()

@app.post("/api/knowledge/search", tags=["知识库"])
async def knowledge_search(query: str, top_k: int = 5):
    """知识库检索"""
    results = rag_engine.search(query, top_k)
    return {"query": query, "results": results, "total": len(results)}

@app.post("/api/knowledge/ask", tags=["知识库"])
async def knowledge_ask(question: str):
    """知识库智能问答"""
    return rag_engine.answer_question(question)

@app.post("/api/knowledge/add", tags=["知识库"])
async def knowledge_add(content: str, title: str = "", category: str = "通用"):
    """添加知识文档"""
    doc = knowledge_loader.load_from_text(content, title, category, "API录入")
    count = rag_engine.add_documents([doc])
    return {"added": count, "document_id": doc["id"]}

@app.post("/api/knowledge/load_defaults", tags=["知识库"])
async def knowledge_load_defaults():
    """加载默认知识库"""
    docs = knowledge_loader.load_default_knowledge()
    count = rag_engine.add_documents(docs)
    return {"loaded": count, "documents": len(docs)}


# ---------- 数据看板 ----------

@app.get("/api/dashboard/summary", tags=["数据看板"])
async def dashboard_summary():
    """看板总览"""
    return dashboard.get_dashboard_summary()

@app.get("/api/dashboard/sales", tags=["数据看板"])
async def dashboard_sales(time_range: str = "30d"):
    """销售趋势"""
    return dashboard.get_sales_trend(time_range)

@app.get("/api/dashboard/categories", tags=["数据看板"])
async def dashboard_categories():
    """品类分析"""
    return dashboard.get_category_analysis()

@app.get("/api/dashboard/agents", tags=["数据看板"])
async def dashboard_agents():
    """Agent状态"""
    return dashboard.get_agent_status()

@app.get("/api/dashboard/agent_logs", tags=["数据看板"])
async def dashboard_agent_logs(limit: int = 50):
    """Agent操作日志"""
    return {"logs": dashboard.get_agent_logs(limit), "total": len(dashboard._agent_logs)}


# ---------- MCP 数据源 ----------

@app.get("/api/mcp/sources", tags=["MCP数据源"])
async def mcp_sources():
    """获取可用数据源"""
    return mcp_connector.get_available_sources()

@app.post("/api/mcp/register", tags=["MCP数据源"])
async def mcp_register(source_name: str, config: Dict[str, Any]):
    """注册数据源"""
    success = mcp_connector.register_source(source_name, config)
    return {"success": success, "source": source_name}

@app.get("/api/mcp/status", tags=["MCP数据源"])
async def mcp_status():
    """数据源连接状态"""
    return mcp_connector.get_source_status()

@app.get("/api/mcp/products", tags=["MCP数据源"])
async def mcp_products(platform: str = "淘宝", category: str = None):
    """获取商品数据"""
    return mcp_connector.fetch_product_data(platform, category)

@app.get("/api/mcp/orders", tags=["MCP数据源"])
async def mcp_orders(platform: str = "淘宝", time_range: str = "最近7天"):
    """获取订单数据"""
    return mcp_connector.fetch_order_data(platform, time_range)


# ---------- 启动事件 ----------

@app.on_event("startup")
async def startup_event():
    logger.info("=== 电商运营 Agent 系统启动 ===")
    logger.info(f"知识库文档数: {len(rag_engine._documents)}")
    logger.info(f"API文档: http://{API_HOST}:{API_PORT}/api/docs")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("=== 电商运营 Agent 系统关闭 ===")
