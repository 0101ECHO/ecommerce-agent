"""定价 Agent - 成本定价、竞品参考、动态调价、利润优化"""

import json
import logging
import math
from datetime import datetime
from typing import Any, Dict, List, Optional, TypedDict

from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import StructuredTool
from langchain_core.language_models import BaseLanguageModel

from config import LLM_MODEL, LLM_API_KEY, LLM_BASE_URL

logger = logging.getLogger(__name__)


# ==================== 定价状态定义 ====================

class PricingState(TypedDict, total=False):
    """定价工作流状态"""
    product_name: str
    cost: float                    # 成本价
    competitor_prices: List[float] # 竞品价格列表
    competitor_avg: float          # 竞品均价
    inventory: int                 # 当前库存
    sales_velocity: float          # 销售速率(件/天)
    target_margin: float           # 目标毛利率
    current_price: float           # 当前售价
    pricing_history: List[Dict]    # 定价历史
    market_demand: str             # 市场需求热度: 高/中/低
    price_elasticity: float        # 价格弹性系数
    final_recommendation: Dict     # 最终定价建议
    status: str                    # 工作流状态


# ==================== 工具函数 ====================

def cost_based_pricing(cost: float, target_margin: float = 0.30) -> str:
    """成本定价法：基于成本和目标毛利率计算基础价格"""
    price = cost / (1 - target_margin)
    margin_amount = price - cost

    # 不同毛利率场景
    scenarios = []
    for margin in [0.20, 0.25, 0.30, 0.35, 0.40, 0.50]:
        p = cost / (1 - margin)
        scenarios.append({
            "target_margin": f"{margin * 100}%",
            "selling_price": round(p, 2),
            "profit_per_unit": round(p - cost, 2)
        })

    return json.dumps({
        "cost": cost,
        "target_margin": target_margin,
        "base_price": round(price, 2),
        "margin_per_unit": round(margin_amount, 2),
        "scenarios": scenarios,
        "note": f"以{target_margin*100}%毛利率计算，建议售价{round(price,2)}元，单品利润{round(margin_amount,2)}元"
    }, ensure_ascii=False, indent=2)


def competitor_reference_pricing(product_category: str, our_cost: float) -> str:
    """竞品参考定价：参考同类竞品价格区间制定策略"""
    # 模拟竞品价格数据
    competitor_data = {
        "美妆护肤": {"min": 39, "max": 299, "avg": 89, "median": 79},
        "3C数码": {"min": 29, "max": 5999, "avg": 299, "median": 199},
        "家居生活": {"min": 19, "max": 499, "avg": 69, "median": 59},
        "服饰鞋包": {"min": 29, "max": 899, "avg": 129, "median": 99},
    }

    prices = competitor_data.get(product_category,
                                  {"min": 30, "max": 300, "avg": 100, "median": 85})

    # 定价策略矩阵
    strategies = [
        {
            "strategy": "低价引流",
            "price_range": f"{prices['min']}-{prices['min']*1.3:.0f}",
            "margin": f"{(1 - our_cost/(prices['min']*1.1))*100:.0f}%",
            "适用场景": "新品冷启动、抢占市场份额",
            "risk": "毛利过低，难以持续"
        },
        {
            "strategy": "跟随定价",
            "price_range": f"{prices['median']}-{prices['avg']}",
            "margin": f"{(1 - our_cost/prices['avg'])*100:.0f}%",
            "适用场景": "品类成熟期、稳定运营",
            "risk": "缺乏差异化优势"
        },
        {
            "strategy": "溢价定价",
            "price_range": f"{prices['avg']}-{prices['max']}",
            "margin": f"{(1 - our_cost/prices['max']*0.7)*100:.0f}%",
            "适用场景": "品牌力强、产品独特",
            "risk": "销量可能偏低"
        },
    ]

    return json.dumps({
        "product_category": product_category,
        "our_cost": our_cost,
        "competitor_prices": prices,
        "pricing_strategies": strategies,
        "recommendation": f"建议采用跟随定价策略，定价区间{prices['median']}-{prices['avg']}元，"
                          f"既保证毛利又不过度偏离市场预期"
    }, ensure_ascii=False, indent=2)


def dynamic_pricing_strategy(current_price: float, inventory: int,
                              sales_velocity: float, market_demand: str) -> str:
    """动态调价策略：根据库存、销量、市场需求动态调整价格"""

    # 基础调整系数
    adjustments = {
        "base_price": current_price,
        "adjustments": []
    }

    # 1. 库存压力调整
    if inventory > 500:
        inv_factor = 0.92  # 降价8%清库存
        adjustments["adjustments"].append({
            "factor": "库存压力",
            "direction": "降价",
            "rate": "8%",
            "reason": f"库存{inventory}件，超过500件警戒线"
        })
    elif inventory < 50:
        inv_factor = 1.05  # 涨价5%，稀缺溢价
        adjustments["adjustments"].append({
            "factor": "库存稀缺",
            "direction": "涨价",
            "rate": "5%",
            "reason": f"库存仅{inventory}件，即将断货"
        })
    else:
        inv_factor = 1.0

    # 2. 销售速率调整
    if sales_velocity > 20:  # 日销20件以上
        vel_factor = 1.03
        adjustments["adjustments"].append({
            "factor": "热销加速",
            "direction": "微涨",
            "rate": "3%",
            "reason": f"日均销售{sales_velocity}件，需求旺盛"
        })
    elif sales_velocity < 5:
        vel_factor = 0.95
        adjustments["adjustments"].append({
            "factor": "销量低迷",
            "direction": "降价",
            "rate": "5%",
            "reason": f"日均仅售{sales_velocity}件，需刺激购买"
        })
    else:
        vel_factor = 1.0

    # 3. 市场需求调整
    demand_factors = {"高": 1.05, "中": 1.0, "低": 0.93}
    demand_factor = demand_factors.get(market_demand, 1.0)
    direction = "溢价" if market_demand == "高" else ("降价" if market_demand == "低" else "持平")
    adjustments["adjustments"].append({
        "factor": "市场需求",
        "direction": direction,
        "rate": f"{abs(demand_factor - 1) * 100:.0f}%",
        "reason": f"市场需求热度：{market_demand}"
    })

    # 综合调整
    final_factor = inv_factor * vel_factor * demand_factor
    new_price = round(current_price * final_factor, 2)

    adjustments["final_price"] = new_price
    adjustments["total_adjustment"] = f"{(final_factor - 1) * 100:+.1f}%"
    adjustments["price_change"] = round(new_price - current_price, 2)

    return json.dumps(adjustments, ensure_ascii=False, indent=2)


def optimize_profit(product_name: str, cost: float, base_price: float,
                    estimated_daily_sales: int = 15) -> str:
    """利润优化：综合考虑销量-价格弹性关系，最大化总利润"""

    # 模拟价格弹性（简化模型）
    # 价格每增加1%，销量下降elasticity%
    elasticity = 1.5  # 典型电商品类弹性

    # 不同定价场景的利润模拟
    scenarios = []
    best_total_profit = 0
    best_scenario = None

    for price_offset in [-20, -10, -5, 0, 5, 10, 15, 20, 30]:
        test_price = base_price + price_offset
        if test_price <= cost:
            continue
        price_change_pct = price_offset / base_price
        sales_change_pct = -elasticity * price_change_pct
        estimated_sales = max(1, int(estimated_daily_sales * (1 + sales_change_pct)))
        daily_profit = (test_price - cost) * estimated_sales
        monthly_profit = daily_profit * 30
        margin_pct = (test_price - cost) / test_price * 100

        scenario = {
            "price": test_price,
            "margin": f"{margin_pct:.1f}%",
            "daily_sales": estimated_sales,
            "daily_profit": round(daily_profit, 2),
            "monthly_profit": round(monthly_profit, 2)
        }
        scenarios.append(scenario)

        if monthly_profit > best_total_profit:
            best_total_profit = monthly_profit
            best_scenario = scenario

    return json.dumps({
        "product_name": product_name,
        "cost": cost,
        "base_price": base_price,
        "elasticity": elasticity,
        "profit_scenarios": scenarios,
        "optimal_price": best_scenario["price"] if best_scenario else base_price,
        "optimal_monthly_profit": best_total_profit,
        "recommendation": f"最优定价{best_scenario['price']}元，"
                          f"毛利率{best_scenario['margin']}，"
                          f"预估日销{best_scenario['daily_sales']}件，"
                          f"月利润{best_scenario['monthly_profit']}元"
    }, ensure_ascii=False, indent=2)


# ==================== Agent 定义 ====================

PRICING_PROMPT = """你是一个专业的电商定价策略师，擅长通过数据分析和定价模型优化商品价格。

你可以使用以下工具来完成任务：
{tools}

使用工具时请遵循以下格式：
Thought: 思考下一步该做什么
Action: 选择要使用的工具
Action Input: 工具的输入参数
Observation: 工具返回的结果
... (可以多次 Thought/Action/Action Input/Observation)
Thought: 我已经获得了足够的信息来给出最终答案
Final Answer: 最终的定价策略和推荐价格

重要规则：
1. 定价必须综合考虑成本、竞品、库存、市场需求四个维度
2. 要给出不同策略下的价格区间和利润预估
3. 动态调价要说明调整原因和预期效果
4. 利润优化要找到销量和毛利的最佳平衡点

开始分析！

用户需求：{input}
{agent_scratchpad}"""


class PricingAgent:
    """定价 Agent"""

    def __init__(self, llm: Optional[BaseLanguageModel] = None):
        self.llm = llm
        self.tools = self._create_tools()
        self.agent_executor = self._create_agent()

    def _create_tools(self) -> List[StructuredTool]:
        """创建定价工具集"""
        return [
            StructuredTool.from_function(
                func=cost_based_pricing,
                name="cost_based_pricing",
                description="成本定价法：基于成本和目标毛利率计算基础价格。输入：cost(成本价)、target_margin(目标毛利率，默认0.30)"
            ),
            StructuredTool.from_function(
                func=competitor_reference_pricing,
                name="competitor_reference_pricing",
                description="竞品参考定价：参考同类竞品价格区间制定策略。输入：product_category(品类)、our_cost(我们的成本价)"
            ),
            StructuredTool.from_function(
                func=dynamic_pricing_strategy,
                name="dynamic_pricing_strategy",
                description="动态调价策略：根据库存、销量、市场需求动态调整价格。输入：current_price(当前价格)、inventory(库存数量)、sales_velocity(日销量)、market_demand(市场需求:高/中/低)"
            ),
            StructuredTool.from_function(
                func=optimize_profit,
                name="optimize_profit",
                description="利润优化：综合考虑销量-价格弹性，最大化总利润。输入：product_name(商品名)、cost(成本)、base_price(基础价格)、estimated_daily_sales(预估日销量)"
            ),
        ]

    def _create_agent(self) -> AgentExecutor:
        """创建 ReAct Agent"""
        prompt = PromptTemplate.from_template(PRICING_PROMPT)
        agent = create_react_agent(self.llm, self.tools, prompt)
        return AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            max_iterations=10,
            handle_parsing_errors=True
        )

    def run(self, query: str) -> str:
        """执行定价分析"""
        logger.info(f"定价Agent启动，查询: {query}")
        try:
            result = self.agent_executor.invoke({"input": query})
            return result["output"]
        except Exception as e:
            logger.error(f"定价Agent执行失败: {e}")
            return f"定价分析失败: {str(e)}"

    def quick_pricing(self, product_name: str, cost: float, category: str) -> Dict[str, Any]:
        """快速定价建议（不经过LLM，直接调用工具链）"""
        cost_data = json.loads(cost_based_pricing(cost))
        competitor_data = json.loads(competitor_reference_pricing(category, cost))
        base_price = cost_data["base_price"]
        profit_data = json.loads(optimize_profit(product_name, cost, base_price))

        # 默认动态调价参数
        dynamic_data = json.loads(dynamic_pricing_strategy(base_price, 200, 15, "中"))

        return {
            "product_name": product_name,
            "cost": cost,
            "category": category,
            "timestamp": datetime.now().isoformat(),
            "cost_based_pricing": cost_data,
            "competitor_reference": competitor_data,
            "dynamic_pricing": dynamic_data,
            "profit_optimization": profit_data,
            "final_recommendation": {
                "suggested_price": profit_data.get("optimal_price", base_price),
                "estimated_monthly_profit": profit_data.get("optimal_monthly_profit", 0),
                "strategy": "综合成本+竞品+弹性优化定价"
            }
        }
