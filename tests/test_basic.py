"""电商运营 Agent 系统 - 基础测试"""

import json
import sys
import os

# 项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.selection import analyze_category, monitor_competitors, research_market, recommend_products
from agents.pricing import cost_based_pricing, competitor_reference_pricing, dynamic_pricing_strategy, optimize_profit
from agents.marketing import generate_copywriting, plan_promotion, analyze_audience, suggest_ab_test
from modules.rag.engine import RAGEngine
from modules.rag.knowledge_loader import KnowledgeLoader
from modules.dashboard.dashboard_engine import DashboardEngine


def test_selection_tools():
    """测试选品工具"""
    print("🧪 测试选品工具...")

    result = analyze_category("美妆护肤")
    data = json.loads(result)
    assert "category" in data
    assert data["category"] == "美妆护肤"
    print("  ✅ 品类分析")

    result = monitor_competitors("美妆护肤", top_n=5)
    data = json.loads(result)
    assert "top_competitors" in data
    print("  ✅ 竞品监控")

    result = research_market("精华液")
    data = json.loads(result)
    assert "keyword" in data
    print("  ✅ 市场调研")

    result = recommend_products("美妆护肤")
    data = json.loads(result)
    assert "recommendations" in data
    assert len(data["recommendations"]) > 0
    print("  ✅ 选品推荐")


def test_pricing_tools():
    """测试定价工具"""
    print("🧪 测试定价工具...")

    result = cost_based_pricing(50, 0.30)
    data = json.loads(result)
    assert "base_price" in data
    assert data["base_price"] == round(50 / 0.7, 2)
    print("  ✅ 成本定价法")

    result = competitor_reference_pricing("美妆护肤", 50)
    data = json.loads(result)
    assert "pricing_strategies" in data
    print("  ✅ 竞品参考定价")

    result = dynamic_pricing_strategy(128, 200, 15, "中")
    data = json.loads(result)
    assert "base_price" in data
    print("  ✅ 动态调价")

    result = optimize_profit("精华液", 50, 128)
    data = json.loads(result)
    assert "optimal_price" in data
    print("  ✅ 利润优化")


def test_marketing_tools():
    """测试营销工具"""
    print("🧪 测试营销工具...")

    result = generate_copywriting("精华液", "深层补水,提亮肤色", "25-35岁女性", "淘宝", "情感共鸣")
    data = json.loads(result)
    assert "generated_titles" in data
    assert len(data["generated_titles"]) > 0
    print("  ✅ 文案生成")

    result = plan_promotion("智能香薰机", 5000, 7, "限时折扣")
    data = json.loads(result)
    assert "budget_allocation" in data
    print("  ✅ 活动策划")

    result = analyze_audience("美妆护肤")
    data = json.loads(result)
    assert "audience_data" in data
    print("  ✅ 受众分析")

    result = suggest_ab_test("精华液", "文案")
    data = json.loads(result)
    assert "test_config" in data
    print("  ✅ A/B测试建议")


def test_rag_engine():
    """测试RAG知识库"""
    print("🧪 测试RAG知识库...")

    engine = RAGEngine(persist_dir="./test_chroma", embedding_model="all-MiniLM-L6-v2")
    engine.initialize()

    loader = KnowledgeLoader()
    docs = loader.load_default_knowledge()
    count = engine.add_documents(docs)
    assert count > 0
    print(f"  ✅ 加载知识文档 ({count}篇)")

    results = engine.search("选品方法论", top_k=3)
    assert len(results) > 0
    print(f"  ✅ 知识检索 ({len(results)}条结果)")

    answer = engine.answer_question("如何做好电商选品？")
    assert "answer" in answer
    print("  ✅ 智能问答")

    stats = engine.get_stats()
    assert "total_documents" in stats
    print(f"  ✅ 知识库统计 ({stats['total_documents']}篇)")


def test_dashboard():
    """测试数据看板"""
    print("🧪 测试数据看板...")

    dashboard = DashboardEngine()

    sales = dashboard.get_sales_trend("30d")
    assert "summary" in sales
    print("  ✅ 销售趋势")

    categories = dashboard.get_category_analysis()
    assert "categories" in categories
    print("  ✅ 品类分析")

    agents = dashboard.get_agent_status()
    assert "agents" in agents
    print("  ✅ Agent状态")


def main():
    """运行所有测试"""
    print("\n" + "=" * 50)
    print("  电商运营 Agent 系统 - 功能测试")
    print("=" * 50 + "\n")

    test_selection_tools()
    test_pricing_tools()
    test_marketing_tools()
    test_rag_engine()
    test_dashboard()

    print("\n" + "=" * 50)
    print("  ✅ 所有测试通过！")
    print("=" * 50 + "\n")


if __name__ == "__main__":
    main()
