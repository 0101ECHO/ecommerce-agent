"""营销 Agent - 文案生成、活动策划、受众分析、A/B测试建议"""

import json
import logging
import random
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import StructuredTool
from langchain_core.language_models import BaseLanguageModel

logger = logging.getLogger(__name__)


# ==================== 工具函数 ====================

def generate_copywriting(product_name: str, selling_points: str,
                          target_audience: str = "25-35岁都市女性",
                          platform: str = "淘宝",
                          style: str = "情感共鸣") -> str:
    """生成电商文案：标题、卖点文案、详情页描述、短视频脚本"""

    # 标题模板库
    title_templates = {
        "情感共鸣": [
            "{product}，让每一天都值得期待",
            "不是所有{product}都能懂你，但这款可以",
            "给生活一点仪式感，从{product}开始",
            "你的精致生活，{product}来守护"
        ],
        "功能导向": [
            "{product}，{point1}解决你的烦恼",
            "{point1}+{point2}，{product}一物两用超值",
            "实测有效！{product}的{point1}让你惊艳",
            "{product}：{point1}×{point2}×{point3}，实力派"
        ],
        "性价比": [
            "不到XX元，{product}让你{point1}",
            "{product}价格砍半，品质不减",
            "工厂直供{product}，省掉中间商差价",
            "同类{product}均价XX元，我们只要XX"
        ],
        "社交种草": [
            "小红书爆推{product}，{point1}实测好评",
            "闺蜜都在用的{product}，你还在犹豫？",
            "抖音10W+点赞{product}，{point1}绝了",
            "{product}刷屏朋友圈，{point1}太能打了"
        ]
    }

    points = selling_points.split(",") if "," in selling_points else selling_points.split("、")
    point1 = points[0].strip() if len(points) > 0 else "高品质"
    point2 = points[1].strip() if len(points) > 1 else "超值"
    point3 = points[2].strip() if len(points) > 2 else point1

    titles = title_templates.get(style, title_templates["情感共鸣"])
    selected_titles = [t.replace("{product}", product_name)
                        .replace("{point1}", point1)
                        .replace("{point2}", point2)
                        .replace("{point3}", point3)
                       for t in random.sample(titles, min(3, len(titles)))]

    # 卖点文案
    selling_copy = f"""
🔥 核心卖点：
✅ {point1} — 这是你最需要的理由
✅ {point2} — 别人没有的差异化
✅ {point3} — 让你下单的最后一推

💡 适用人群：{target_audience}
📍 购买渠道：{platform}
"""

    # 详情页文案
    detail_copy = f"""
【产品介绍】
{product_name}，专为{target_audience}打造。

【为什么选择我们】
· {point1}：不同于市面同类产品，我们做了升级优化
· {point2}：独家特色，竞品无法复制
· {point3}：真实的用户反馈，好评率95%+

【使用场景】
· 日常居家：提升生活品质
· 节日送礼：体面又实用
· 自用推荐：性价比之选

【温馨提示】
库存有限，早下单早享受！
"""

    # 短视频脚本（30秒）
    video_script = f"""
【0-5秒】钩子：你还在用那种{point1}不好的{product_name}吗？
【5-15秒】展示：看看我们的{product_name}，{point1}有多厉害
【15-20秒】对比：和竞品放在一起，差距一目了然
【20-25秒】口碑：真实用户说"这{product_name}真的{point2}"
【25-30秒】促单：现在下单立减XX元，点击下方链接
"""

    return json.dumps({
        "product_name": product_name,
        "selling_points": selling_points,
        "target_audience": target_audience,
        "platform": platform,
        "style": style,
        "generated_titles": selected_titles,
        "selling_copy": selling_copy.strip(),
        "detail_copy": detail_copy.strip(),
        "video_script": video_script.strip(),
        "generation_time": datetime.now().isoformat()
    }, ensure_ascii=False, indent=2)


def plan_promotion(product_name: str, budget: float = 5000,
                   duration_days: int = 7,
                   promotion_type: str = "限时折扣") -> str:
    """活动策划：活动方案、资源分配、时间线、预期ROI"""

    # 活动类型与策略
    promotion_templates = {
        "限时折扣": {
            "discount_range": "15%-30%",
            "best_timing": "周末+晚间8-10点",
            "traffic_source": "搜索+推荐位",
            "conversion_boost": "2-3倍"
        },
        "满减活动": {
            "threshold": f"满{int(budget*0.3)}减{int(budget*0.1)}",
            "best_timing": "大促节点前预热",
            "traffic_source": "活动会场+社群",
            "conversion_boost": "1.5-2倍"
        },
        "新品首发": {
            "strategy": "前100名半价+限量赠品",
            "best_timing": "工作日10-12点首发",
            "traffic_source": "直播+KOL种草",
            "conversion_boost": "3-5倍"
        },
        "组合套餐": {
            "bundle_price": "单品7折+搭配5折",
            "best_timing": "全年适用，大促加码",
            "traffic_source": "详情页推荐+客服引导",
            "conversion_boost": "1.8-2.5倍"
        },
    }

    template = promotion_templates.get(promotion_type, promotion_templates["限时折扣"])

    # 资源分配
    budget_allocation = {
        "广告投放": round(budget * 0.35, 2),
        "KOL合作": round(budget * 0.25, 2),
        "优惠券补贴": round(budget * 0.20, 2),
        "直播费用": round(budget * 0.15, 2),
        "应急储备": round(budget * 0.05, 2)
    }

    # 时间线
    start_date = datetime.now()
    timeline = [
        {"day": -3, "task": "预热期：社群预告+KOL种草"},
        {"day": -1, "task": "倒计时提醒：朋友圈+短信推送"},
        {"day": 0, "task": "活动上线：全渠道同步爆发"},
        {"day": 1, "task": "数据监控：实时调整投放策略"},
        {"day": 3, "task": "中期复盘：优化转化率"},
        {"day": duration_days, "task": "活动结束：复盘总结+用户沉淀"},
    ]

    # 预期ROI
    estimated_roi = round(budget * 3.5, 2)

    return json.dumps({
        "product_name": product_name,
        "promotion_type": promotion_type,
        "budget": budget,
        "duration_days": duration_days,
        "template": template,
        "budget_allocation": budget_allocation,
        "timeline": timeline,
        "estimated_sales": f"{int(budget * 0.8)}-{int(budget * 1.5)}件",
        "estimated_roi": estimated_roi,
        "roi_ratio": f"{estimated_roi / budget:.1f}x",
        "risk_notes": [
            "关注竞品是否同期促销",
            "确保库存充足避免断货",
            "预留客服人力应对咨询高峰",
            "关注退款率控制在5%以内"
        ]
    }, ensure_ascii=False, indent=2)


def analyze_audience(product_category: str, price_range: str = "50-200") -> str:
    """受众分析：人口画像、消费偏好、触媒习惯、购买路径"""

    audiences = {
        "美妆护肤": {
            "core_segments": [
                {"name": "成分党女性", "age": "25-30", "ratio": "35%",
                 "features": "关注成分表，偏好小众品牌，高复购率"},
                {"name": "颜值经济男性", "age": "20-28", "ratio": "18%",
                 "features": "男性护肤意识觉醒，偏好简洁高效产品"},
                {"name": "宝妈群体", "age": "28-35", "ratio": "22%",
                 "features": "追求安全温和，愿意为亲子产品溢价"},
                {"name": "银发群体", "age": "50+", "ratio": "8%",
                 "features": "抗衰老需求强，信赖大牌，线下转线上"}
            ],
            "preferred_platforms": ["小红书(40%)", "抖音(30%)", "淘宝(25%)", "微信(5%)"],
            "purchase_path": "种草→搜索→比价→下单",
            "price_sensitivity": "中等，愿意为功效溢价"
        },
        "3C数码": {
            "core_segments": [
                {"name": "极客男性", "age": "25-35", "ratio": "40%",
                 "features": "关注参数评测，首发必买，社交分享意愿强"},
                {"name": "实用主义者", "age": "30-45", "ratio": "30%",
                 "features": "看重性价比和耐用性，替换周期长"},
                {"name": "潮流青年", "age": "18-25", "ratio": "20%",
                 "features": "颜值优先，社交属性强，跟随热点"},
                {"name": "企业采购", "age": "不限", "ratio": "10%",
                 "features": "批量采购，看重售后和批量折扣"}
            ],
            "preferred_platforms": ["京东(45%)", "抖音(25%)", "淘宝(20%)", "B站(10%)"],
            "purchase_path": "评测→对比→京东下单",
            "price_sensitivity": "低-中，关注品质保障"
        },
    }

    data = audiences.get(product_category, {
        "core_segments": [
            {"name": "理性消费者", "age": "25-35", "ratio": "45%",
             "features": "比价+看评价，性价比导向"},
            {"name": "冲动型消费者", "age": "18-28", "ratio": "30%",
             "features": "直播/短视频驱动，容易被限时优惠吸引"},
            {"name": "品牌忠诚者", "age": "30+", "ratio": "25%",
             "features": "复购为主，对价格不太敏感"}
        ],
        "preferred_platforms": ["淘宝(40%)", "抖音(30%)", "京东(20%)", "拼多多(10%)"],
        "purchase_path": "曝光→兴趣→搜索→下单",
        "price_sensitivity": "中等"
    })

    return json.dumps({
        "product_category": product_category,
        "price_range": price_range,
        "audience_data": data,
        "marketing_channel_recommendation": f"建议重点投放{data['preferred_platforms'][0]}，"
                                             f"次重点{data['preferred_platforms'][1]}",
        "content_strategy": f"针对核心受众{data['core_segments'][0]['name']}，"
                            f"创作{data['purchase_path']}路径内容",
        "analysis_time": datetime.now().isoformat()
    }, ensure_ascii=False, indent=2)


def suggest_ab_test(product_name: str, test_dimension: str = "文案") -> str:
    """A/B测试建议：测试维度、变量设计、预期结果、评估标准"""

    dimensions = {
        "文案": {
            "variable": "商品标题文案风格",
            "group_a": {"name": "情感共鸣型", "example": f"{product_name}，懂你的每一天",
                        "hypothesis": "情感驱动型标题转化率高"},
            "group_b": {"name": "功能卖点型", "example": f"{product_name}，3大核心功能实测有效",
                        "hypothesis": "功能明确型标题点击率高"},
            "metric": "标题点击率(CTR)",
            "sample_size": "每组至少500次曝光",
            "duration": "3-5天",
            "significance": "p<0.05"
        },
        "价格": {
            "variable": "定价策略",
            "group_a": {"name": "标准定价", "example": "¥128",
                        "hypothesis": "标准定价更信任"},
            "group_b": {"name": "折扣定价", "example": "¥128 原价¥168",
                        "hypothesis": "折扣定价转化率高"},
            "metric": "下单转化率(CVR)",
            "sample_size": "每组至少100次点击",
            "duration": "5-7天",
            "significance": "p<0.05"
        },
        "图片": {
            "variable": "主图风格",
            "group_a": {"name": "产品白底图", "example": "清晰产品展示+参数标注",
                        "hypothesis": "白底图更显专业"},
            "group_b": {"name": "场景生活图", "example": "使用场景+模特展示",
                        "hypothesis": "场景图更有代入感"},
            "metric": "主图点击率(CTR)",
            "sample_size": "每组至少1000次曝光",
            "duration": "3天",
            "significance": "p<0.05"
        },
        "投放": {
            "variable": "投放渠道",
            "group_a": {"name": "搜索广告", "example": "关键词精准投放",
                        "hypothesis": "搜索渠道ROI高"},
            "group_b": {"name": "信息流广告", "example": "兴趣标签投放",
                        "hypothesis": "信息流曝光量大"},
            "metric": "投入产出比(ROI)",
            "sample_size": "每组至少2000元预算",
            "duration": "7天",
            "significance": "ROI差异>20%"
        }
    }

    test_config = dimensions.get(test_dimension, dimensions["文案"])

    return json.dumps({
        "product_name": product_name,
        "test_dimension": test_dimension,
        "test_config": test_config,
        "execution_plan": [
            "1. 确定测试变量和指标",
            "2. 设计两组变量（A/B）",
            "3. 确保样本量满足统计显著性",
            "4. 同步上线，随机分流",
            "5. 收集数据，等待测试周期结束",
            "6. 统计分析，选择优胜方案",
            "7. 全量推广优胜方案"
        ],
        "expected_outcome": f"预计{test_config['duration']}内可得出结论，"
                            f"优胜方案{test_config['metric']}提升10-30%",
        "analysis_time": datetime.now().isoformat()
    }, ensure_ascii=False, indent=2)


# ==================== Agent 定义 ====================

MARKETING_PROMPT = """你是一个专业的电商营销策划师，擅长创作高转化文案和策划营销活动。

你可以使用以下工具来完成任务：
{tools}

使用工具时请遵循以下格式：
Thought: 思考下一步该做什么
Action: 选择要使用的工具
Action Input: 工具的输入参数
Observation: 工具返回的结果
... (可以多次 Thought/Action/Action Input/Observation)
Thought: 我已经获得了足够的信息来给出最终答案
Final Answer: 最终的营销方案和执行建议

重要规则：
1. 文案要贴合目标人群，平台风格差异要区分
2. 活动策划要给出完整的预算分配和时间线
3. 受众分析要基于数据，不要主观臆断
4. A/B测试设计要满足统计显著性要求
5. 所有输出必须可直接落地执行

开始策划！

用户需求：{input}
{agent_scratchpad}"""


class MarketingAgent:
    """营销 Agent"""

    def __init__(self, llm: Optional[BaseLanguageModel] = None):
        self.llm = llm
        self.tools = self._create_tools()
        self.agent_executor = self._create_agent()

    def _create_tools(self) -> List[StructuredTool]:
        """创建营销工具集"""
        return [
            StructuredTool.from_function(
                func=generate_copywriting,
                name="generate_copywriting",
                description="生成电商文案：标题、卖点文案、详情页、短视频脚本。输入：product_name(商品名)、selling_points(卖点)、target_audience(目标人群)、platform(平台)、style(文案风格)"
            ),
            StructuredTool.from_function(
                func=plan_promotion,
                name="plan_promotion",
                description="活动策划：方案、预算、时间线、ROI预估。输入：product_name(商品名)、budget(预算)、duration_days(活动天数)、promotion_type(活动类型)"
            ),
            StructuredTool.from_function(
                func=analyze_audience,
                name="analyze_audience",
                description="受众分析：人口画像、消费偏好、触媒习惯。输入：product_category(品类)、price_range(价格区间)"
            ),
            StructuredTool.from_function(
                func=suggest_ab_test,
                name="suggest_ab_test",
                description="A/B测试建议：测试设计、变量、评估标准。输入：product_name(商品名)、test_dimension(测试维度:文案/价格/图片/投放)"
            ),
        ]

    def _create_agent(self) -> AgentExecutor:
        """创建 ReAct Agent"""
        prompt = PromptTemplate.from_template(MARKETING_PROMPT)
        agent = create_react_agent(self.llm, self.tools, prompt)
        return AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            max_iterations=10,
            handle_parsing_errors=True
        )

    def run(self, query: str) -> str:
        """执行营销策划"""
        logger.info(f"营销Agent启动，查询: {query}")
        try:
            result = self.agent_executor.invoke({"input": query})
            return result["output"]
        except Exception as e:
            logger.error(f"营销Agent执行失败: {e}")
            return f"营销策划失败: {str(e)}"

    def quick_marketing(self, product_name: str, category: str,
                        selling_points: str) -> Dict[str, Any]:
        """快速营销方案（不经过LLM，直接调用工具链）"""
        copy_data = json.loads(generate_copywriting(product_name, selling_points))
        audience_data = json.loads(analyze_audience(category))
        promotion_data = json.loads(plan_promotion(product_name))
        ab_data = json.loads(suggest_ab_test(product_name))

        return {
            "product_name": product_name,
            "category": category,
            "timestamp": datetime.now().isoformat(),
            "copywriting": copy_data,
            "audience": audience_data,
            "promotion": promotion_data,
            "ab_test": ab_data
        }
