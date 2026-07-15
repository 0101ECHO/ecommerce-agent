"""选品 Agent - 品类分析、竞品监控、市场调研、选品推荐"""

import json
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import StructuredTool
from langchain_core.language_models import BaseLanguageModel

from config import LLM_MODEL, LLM_API_KEY, LLM_BASE_URL

logger = logging.getLogger(__name__)


# ==================== 工具函数 ====================

def analyze_category(category: str, time_range: str = "30d") -> str:
    """分析品类趋势：增长率、季节性、竞争度、市场规模"""
    # 模拟数据分析结果（实际应接入电商API）
    trends = {
        "美妆护肤": {
            "market_size": "4500亿",
            "growth_rate": "18.5%",
            "seasonality": "双11/618大促爆发，日常稳定",
            "competition_level": "高",
            "top_brands": ["欧莱雅", "兰蔻", "完美日记", "花西子"],
            "trend_keywords": ["抗衰老", "成分党", "国潮美妆", "男士护肤"],
            "avg_price_range": "50-300元",
            "hot_subcategories": ["精华液", "面膜", "防晒霜"]
        },
        "3C数码": {
            "market_size": "2800亿",
            "growth_rate": "12.3%",
            "seasonality": "新品发布季+大促双高峰",
            "competition_level": "极高",
            "top_brands": ["苹果", "华为", "小米", "OPPO"],
            "trend_keywords": ["AI硬件", "智能家居", "折叠屏", "无线充电"],
            "avg_price_range": "100-5000元",
            "hot_subcategories": ["智能手表", "TWS耳机", "便携投影"]
        },
        "家居生活": {
            "market_size": "3200亿",
            "growth_rate": "15.8%",
            "seasonality": "春秋换装季+大促",
            "competition_level": "中",
            "top_brands": ["网易严选", "无印良品", "宜家"],
            "trend_keywords": ["极简风", "智能家电", "宠物经济", "收纳神器"],
            "avg_price_range": "20-500元",
            "hot_subcategories": ["智能台灯", "收纳盒", "宠物用品"]
        }
    }

    result = trends.get(category, {
        "market_size": "暂无数据",
        "growth_rate": "暂无数据",
        "seasonality": "暂无数据",
        "competition_level": "暂无数据",
        "trend_keywords": [],
        "avg_price_range": "暂无数据"
    })

    return json.dumps({
        "category": category,
        "time_range": time_range,
        "analysis_time": datetime.now().isoformat(),
        "data": result,
        "recommendation": f"品类'{category}'当前市场增长率{result.get('growth_rate', 'N/A')}，"
                          f"竞争度{result.get('competition_level', 'N/A')}，"
                          f"热门关键词：{', '.join(result.get('trend_keywords', []))}"
    }, ensure_ascii=False, indent=2)


def monitor_competitors(product_category: str, top_n: int = 10) -> str:
    """监控竞品：上新动态、价格走势、销量排名、营销策略"""
    competitors = [
        {"name": "品牌A", "new_products": 3, "avg_price": 89, "sales_rank": 1,
         "marketing_strategy": "直播带货+社群运营", "price_trend": "↓5%"},
        {"name": "品牌B", "new_products": 1, "avg_price": 129, "sales_rank": 3,
         "marketing_strategy": "KOL种草+短视频", "price_trend": "↑3%"},
        {"name": "品牌C", "new_products": 5, "avg_price": 59, "sales_rank": 2,
         "marketing_strategy": "低价引流+私域转化", "price_trend": "稳定"},
        {"name": "品牌D", "new_products": 2, "avg_price": 199, "sales_rank": 8,
         "marketing_strategy": "高端定位+品牌联名", "price_trend": "↑8%"},
        {"name": "品牌E", "new_products": 4, "avg_price": 45, "sales_rank": 4,
         "marketing_strategy": "拼多多低价+抖音自播", "price_trend": "↓12%"},
    ]

    return json.dumps({
        "category": product_category,
        "monitor_time": datetime.now().isoformat(),
        "top_competitors": competitors[:top_n],
        "insights": [
            "头部品牌集中度高，前3名占60%市场份额",
            "低价策略品牌上新频率高，价格持续下行",
            "高端品牌依靠联名维持溢价能力",
            "直播带货成为主流营销渠道"
        ]
    }, ensure_ascii=False, indent=2)


def research_market(keyword: str, platform: str = "全网") -> str:
    """市场调研：搜索热度、用户需求、痛点分析、蓝海机会"""
    research_data = {
        "search_volume": {
            "淘宝": 85000,
            "京东": 42000,
            "拼多多": 63000,
            "抖音": 120000
        },
        "user_demands": [
            {"demand": "性价比", "weight": 35},
            {"demand": "品质保障", "weight": 28},
            {"demand": "便捷购买", "weight": 20},
            {"demand": "个性化", "weight": 17}
        ],
        "pain_points": [
            "同质化严重，缺乏差异化",
            "售后体验差，退换货流程繁琐",
            "虚假宣传，实际体验不符预期",
            "物流慢，包装简陋"
        ],
        "blue_ocean": [
            {"opportunity": "细分场景专用产品", "confidence": 0.85},
            {"opportunity": "环保/可持续品类", "confidence": 0.78},
            {"opportunity": "银发族专属产品", "confidence": 0.72},
            {"opportunity": "宠物高端定制", "confidence": 0.68}
        ]
    }

    return json.dumps({
        "keyword": keyword,
        "platform": platform,
        "research_time": datetime.now().isoformat(),
        "data": research_data,
        "conclusion": f"关键词'{keyword}'在各平台均有较高搜索量，"
                      f"用户核心需求为性价比(35%)和品质(28%)，"
                      f"蓝海机会集中在细分场景和环保品类"
    }, ensure_ascii=False, indent=2)


def recommend_products(category: str, budget_range: str = "50-200",
                       target_audience: str = "25-35岁女性") -> str:
    """基于数据分析推荐潜力商品"""
    recommendations = [
        {
            "product": "玻尿酸精华液",
            "score": 92,
            "reason": "搜索增长35%, 竞品定价空间大, 复购率高",
            "estimated_margin": "45%",
            "risk_level": "低",
            "suggested_price": "128元",
            "key_differentiator": "添加烟酰胺双效成分"
        },
        {
            "product": "智能香薰机",
            "score": 87,
            "reason": "家居智能化趋势, 客单价适中, 送礼场景丰富",
            "estimated_margin": "55%",
            "risk_level": "中",
            "suggested_price": "168元",
            "key_differentiator": "APP控制+定时功能"
        },
        {
            "product": "宠物自动喂食器",
            "score": 83,
            "reason": "宠物经济持续升温, 功能性刚需, 毛利可观",
            "estimated_margin": "50%",
            "risk_level": "中",
            "suggested_price": "199元",
            "key_differentiator": "视频监控+远程投放"
        },
        {
            "product": "便携筋膜枪",
            "score": 78,
            "reason": "健康消费崛起, 体积小型化趋势, 差异化空间大",
            "estimated_margin": "40%",
            "risk_level": "低",
            "suggested_price": "89元",
            "key_differentiator": "迷你便携+4档力度"
        }
    ]

    return json.dumps({
        "category": category,
        "budget_range": budget_range,
        "target_audience": target_audience,
        "recommend_time": datetime.now().isoformat(),
        "recommendations": recommendations,
        "top_pick": recommendations[0],
        "strategy": f"优先推荐'{recommendations[0]['product']}'，"
                    f"综合评分{recommendations[0]['score']}分，"
                    f"预估毛利{recommendations[0]['estimated_margin']}，"
                    f"差异化策略：{recommendations[0]['key_differentiator']}"
    }, ensure_ascii=False, indent=2)


# ==================== Agent 定义 ====================

SELECTION_PROMPT = """你是一个专业的电商选品分析师，擅长通过数据分析发现市场机会。

你可以使用以下工具来完成任务：
{tools}

使用工具时请遵循以下格式：
Thought: 思考下一步该做什么
Action: 选择要使用的工具
Action Input: 工具的输入参数（JSON格式）
Observation: 工具返回的结果
... (可以多次 Thought/Action/Action Input/Observation)
Thought: 我已经获得了足够的信息来给出最终答案
Final Answer: 最终的选品分析和推荐结论

重要规则：
1. 选品分析必须基于数据，不要凭直觉做判断
2. 必须综合考虑品类趋势、竞品情况、用户需求三个维度
3. 推荐结论要包含具体商品、评分、毛利预估和差异化策略
4. 每次分析都要标注数据来源和时间

开始分析！

用户需求：{input}
{agent_scratchpad}"""


class SelectionAgent:
    """选品 Agent"""

    def __init__(self, llm: Optional[BaseLanguageModel] = None):
        self.llm = llm
        self.tools = self._create_tools()
        self.agent_executor = self._create_agent()

    def _create_tools(self) -> List[StructuredTool]:
        """创建选品工具集"""
        return [
            StructuredTool.from_function(
                func=analyze_category,
                name="analyze_category",
                description="分析品类趋势、市场规模、竞争度、热门关键词。输入：category(品类名称)、time_range(时间范围，默认30d)"
            ),
            StructuredTool.from_function(
                func=monitor_competitors,
                name="monitor_competitors",
                description="监控竞品动态：上新、价格、销量、营销策略。输入：product_category(品类)、top_n(前N名，默认10)"
            ),
            StructuredTool.from_function(
                func=research_market,
                name="research_market",
                description="市场调研：搜索热度、用户需求、痛点分析、蓝海机会。输入：keyword(关键词)、platform(平台，默认全网)"
            ),
            StructuredTool.from_function(
                func=recommend_products,
                name="recommend_products",
                description="基于数据分析推荐潜力商品。输入：category(品类)、budget_range(预算范围)、target_audience(目标人群)"
            ),
        ]

    def _create_agent(self) -> AgentExecutor:
        """创建 ReAct Agent"""
        prompt = PromptTemplate.from_template(SELECTION_PROMPT)
        agent = create_react_agent(self.llm, self.tools, prompt)
        return AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            max_iterations=10,
            handle_parsing_errors=True
        )

    def run(self, query: str) -> str:
        """执行选品分析"""
        logger.info(f"选品Agent启动，查询: {query}")
        try:
            result = self.agent_executor.invoke({"input": query})
            return result["output"]
        except Exception as e:
            logger.error(f"选品Agent执行失败: {e}")
            return f"选品分析失败: {str(e)}"

    def quick_recommend(self, category: str) -> Dict[str, Any]:
        """快速推荐（不经过LLM，直接调用工具）"""
        category_analysis = analyze_category(category)
        competitor_data = monitor_competitors(category)
        market_research = research_market(category)
        product_recommendation = recommend_products(category)

        return {
            "category": category,
            "timestamp": datetime.now().isoformat(),
            "category_analysis": json.loads(category_analysis),
            "competitor_data": json.loads(competitor_data),
            "market_research": json.loads(market_research),
            "product_recommendation": json.loads(product_recommendation)
        }
