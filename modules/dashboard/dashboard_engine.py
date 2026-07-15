"""数据看板引擎 - 销售趋势、品类分析、Agent 状态监控"""

import json
import logging
import random
from datetime import datetime, timedelta
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


class DashboardEngine:
    """数据看板引擎，提供各类运营数据接口"""

    def __init__(self):
        self._sales_data = self._generate_mock_sales_data()
        self._agent_logs = []

    def _generate_mock_sales_data(self) -> Dict[str, Any]:
        """生成模拟销售数据（实际应接入电商平台API）"""
        days = 30
        daily_sales = []
        daily_revenue = []

        base_sales = 150
        base_revenue = 12000

        for i in range(days):
            date = (datetime.now() - timedelta(days=days - i)).strftime("%Y-%m-%d")
            # 模拟波动
            sales = base_sales + random.randint(-30, 50)
            # 周末销量更高
            day_of_week = (datetime.now() - timedelta(days=days - i)).weekday()
            if day_of_week >= 5:
                sales = int(sales * 1.3)

            revenue = sales * (80 + random.randint(-10, 20))

            daily_sales.append({"date": date, "sales": sales})
            daily_revenue.append({"date": date, "revenue": revenue})

        return {
            "daily_sales": daily_sales,
            "daily_revenue": daily_revenue,
            "total_sales_30d": sum(d["sales"] for d in daily_sales),
            "total_revenue_30d": sum(d["revenue"] for d in daily_revenue),
            "avg_daily_sales": sum(d["sales"] for d in daily_sales) // days,
            "avg_daily_revenue": sum(d["revenue"] for d in daily_revenue) // days,
            "peak_day": max(daily_sales, key=lambda x: x["sales"]),
            "worst_day": min(daily_sales, key=lambda x: x["sales"])
        }

    def get_sales_trend(self, time_range: str = "30d") -> Dict[str, Any]:
        """获取销售趋势数据"""
        data = self._sales_data
        return {
            "time_range": time_range,
            "summary": {
                "总销量": data["total_sales_30d"],
                "总营收": f"¥{data['total_revenue_30d']:,}",
                "日均销量": data["avg_daily_sales"],
                "日均营收": f"¥{data['avg_daily_revenue']:,}",
                "峰值日": data["peak_day"]["date"],
                "峰值销量": data["peak_day"]["sales"],
                "低谷日": data["worst_day"]["date"],
                "低谷销量": data["worst_day"]["sales"],
                "增长趋势": "环比上升12.3%",
            },
            "daily_data": data["daily_sales"],
            "revenue_data": data["daily_revenue"],
            "timestamp": datetime.now().isoformat()
        }

    def get_category_analysis(self) -> Dict[str, Any]:
        """获取品类分析数据"""
        categories = [
            {"name": "美妆护肤", "sales_ratio": "35%", "growth": "+18%",
             "avg_price": 89, "top_product": "精华液", "margin": "42%"},
            {"name": "3C数码", "sales_ratio": "22%", "growth": "+12%",
             "avg_price": 299, "top_product": "智能手表", "margin": "35%"},
            {"name": "家居生活", "sales_ratio": "18%", "growth": "+15%",
             "avg_price": 69, "top_product": "智能台灯", "margin": "50%"},
            {"name": "服饰鞋包", "sales_ratio": "15%", "growth": "+8%",
             "avg_price": 129, "top_product": "运动鞋", "margin": "38%"},
            {"name": "食品饮料", "sales_ratio": "10%", "growth": "+22%",
             "avg_price": 39, "top_product": "坚果礼盒", "margin": "55%"},
        ]

        return {
            "categories": categories,
            "top_category": categories[0]["name"],
            "fastest_growth": "食品饮料(+22%)",
            "highest_margin": "家居生活(50%)",
            "timestamp": datetime.now().isoformat()
        }

    def get_agent_status(self) -> Dict[str, Any]:
        """获取 Agent 运行状态"""
        return {
            "agents": [
                {
                    "name": "选品 Agent",
                    "status": "运行中",
                    "last_task": "分析美妆护肤品类趋势",
                    "last_run": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "tasks_today": 12,
                    "avg_response_time": "3.2秒",
                    "success_rate": "95%"
                },
                {
                    "name": "定价 Agent",
                    "status": "运行中",
                    "last_task": "精华液动态定价调整",
                    "last_run": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "tasks_today": 8,
                    "avg_response_time": "2.8秒",
                    "success_rate": "92%"
                },
                {
                    "name": "营销 Agent",
                    "status": "运行中",
                    "last_task": "生成智能手表推广文案",
                    "last_run": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "tasks_today": 15,
                    "avg_response_time": "4.5秒",
                    "success_rate": "88%"
                },
            ],
            "system_status": {
                "LLM服务": "正常",
                "知识库": "正常 (52篇文档)",
                "向量数据库": "正常",
                "MCP连接": "正常 (3个数据源)"
            },
            "timestamp": datetime.now().isoformat()
        }

    def add_agent_log(self, agent_name: str, task: str, result: str,
                       status: str = "成功"):
        """记录 Agent 操作日志"""
        log = {
            "agent": agent_name,
            "task": task,
            "result": result[:200],  # 截取前200字
            "status": status,
            "timestamp": datetime.now().isoformat()
        }
        self._agent_logs.append(log)

    def get_agent_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        """获取 Agent 操作日志"""
        return self._agent_logs[-limit:]

    def get_dashboard_summary(self) -> Dict[str, Any]:
        """获取看板总览数据"""
        return {
            "sales": self.get_sales_trend("30d"),
            "categories": self.get_category_analysis(),
            "agents": self.get_agent_status(),
            "quick_stats": {
                "今日销量": self._sales_data["daily_sales"][-1]["sales"],
                "今日营收": f"¥{self._sales_data['daily_revenue'][-1]['revenue']:,}",
                "库存预警": "3个商品库存低于50",
                "待处理任务": 5
            }
        }
