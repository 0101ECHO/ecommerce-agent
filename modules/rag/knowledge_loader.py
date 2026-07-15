"""知识文档加载器 - 从不同格式加载运营知识到知识库"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


class KnowledgeLoader:
    """知识文档加载器，支持多种格式"""

    def __init__(self, knowledge_dir: str = None):
        self.knowledge_dir = Path(knowledge_dir or "./data/knowledge")

    def load_from_text(self, content: str, title: str = "",
                       category: str = "通用", source: str = "手动录入") -> Dict[str, Any]:
        """从纯文本加载知识"""
        return {
            "id": f"txt_{hash(content) % 100000}",
            "content": content,
            "metadata": {
                "title": title,
                "category": category,
                "source": source,
                "format": "text",
                "length": len(content)
            }
        }

    def load_from_json(self, file_path: str) -> List[Dict[str, Any]]:
        """从JSON文件加载知识"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        documents = []
        if isinstance(data, list):
            for item in data:
                doc = {
                    "id": item.get("id", f"json_{len(documents)}"),
                    "content": item.get("content", json.dumps(item, ensure_ascii=False)),
                    "metadata": {
                        "title": item.get("title", ""),
                        "category": item.get("category", "通用"),
                        "source": file_path,
                        "format": "json"
                    }
                }
                documents.append(doc)
        elif isinstance(data, dict):
            doc = {
                "id": data.get("id", f"json_0"),
                "content": data.get("content", json.dumps(data, ensure_ascii=False)),
                "metadata": {
                    "title": data.get("title", ""),
                    "category": data.get("category", "通用"),
                    "source": file_path,
                    "format": "json"
                }
            }
            documents.append(doc)

        logger.info(f"从 {file_path} 加载了 {len(documents)} 篇文档")
        return documents

    def load_from_directory(self, dir_path: str = None) -> List[Dict[str, Any]]:
        """从目录批量加载知识文件"""
        target_dir = Path(dir_path) if dir_path else self.knowledge_dir
        documents = []

        if not target_dir.exists():
            logger.warning(f"知识目录不存在: {target_dir}")
            return documents

        for file in target_dir.iterdir():
            if file.suffix == '.json':
                documents.extend(self.load_from_json(str(file)))
            elif file.suffix == '.txt':
                content = file.read_text(encoding='utf-8')
                doc = self.load_from_text(
                    content=content,
                    title=file.stem,
                    category=file.stem.split('_')[0] if '_' in file.stem else "通用",
                    source=str(file)
                )
                documents.append(doc)

        logger.info(f"从 {target_dir} 加载了 {len(documents)} 篇文档")
        return documents

    def load_default_knowledge(self) -> List[Dict[str, Any]]:
        """加载默认运营知识库"""
        default_docs = [
            self.load_from_text(
                content="""电商选品核心方法论：

1. 数据驱动选品：通过搜索热度、竞品分析、用户评价三大维度筛选潜力商品
2. 季节性选品：提前2-3个月布局季节性商品，确保供应链充足
3. 差异化选品：寻找竞品薄弱环节，打造差异化卖点
4. 测试验证：小批量测试验证市场反馈，再决定是否加大投入

选品评分公式：综合评分 = 市场需求(40%) + 竞争程度(25%) + 利润空间(20%) + 供应链难度(15%)""",
                title="选品方法论",
                category="选品",
                source="运营手册"
            ),
            self.load_from_text(
                content="""电商定价策略指南：

1. 成本定价法：成本/(1-目标毛利率)，适合新品冷启动
2. 竞品参考定价：参考竞品均价±20%区间，跟随或差异化定价
3. 动态定价：根据库存压力、销售速率、市场需求实时调整
4. 心理定价：利用尾数效应(如99而非100)、锚点效应等
5. 促销定价：限时折扣、满减、组合套餐等提升转化

定价禁忌：
- 不要低于成本价倾销（恶性竞争）
- 不要频繁大幅度调价（影响信任）
- 不要忽略竞品动态（信息滞后）""",
                title="定价策略指南",
                category="定价",
                source="运营手册"
            ),
            self.load_from_text(
                content="""电商营销文案创作方法：

1. 情感共鸣型：建立情感连接，让用户觉得"这产品懂我"
2. 功能卖点型：直击痛点，明确功能效果，适合理性消费者
3. 性价比型：对比同类价格，突出超值感，适合价格敏感用户
4. 社交种草型：引用真实反馈+数据，增强可信度

各平台文案特点：
- 淘宝：标题30字以内，堆砌关键词，侧重搜索优化
- 小红书：故事化+场景化，emoji丰富，侧重种草
- 抖音：口语化+节奏感，15秒内必须出钩子
- 京东：参数+对比，专业感强，侧重品质""",
                title="营销文案方法论",
                category="营销",
                source="运营手册"
            ),
            self.load_from_text(
                content="""电商运营数据看板核心指标：

流量指标：
- PV/UV：页面浏览量/独立访客数
- CTR：点击率，衡量标题/图片吸引力
- 流量来源占比：搜索/推荐/广告/私域

转化指标：
- CVR：转化率，核心运营指标
- 购物车添加率：兴趣到意向的转化
- 客单价：平均每单金额

营销指标：
- ROI：投入产出比，广告效果衡量
- CAC：获客成本
- LTV：客户终身价值
- 复购率：衡量用户忠诚度

库存指标：
- 库存周转率：衡量库存效率
- 滞销率：滞销商品占比
- 断货率：缺货导致的机会损失""",
                title="运营数据指标",
                category="数据",
                source="运营手册"
            ),
            self.load_from_text(
                content="""电商活动策划要点：

1. 大促节点：双11、618、年货节、七夕等，需提前1个月筹备
2. 活动类型：
   - 限时折扣：制造紧迫感，转化率提升2-3倍
   - 满减活动：提升客单价，适合日用品
   - 组合套餐：连带销售，客单价+30%
   - 新品首发：限量+独家，制造稀缺感

3. 预算分配建议：
   - 广告投放：35%（搜索+信息流）
   - KOL合作：25%（头部+中腰部）
   - 优惠补贴：20%（优惠券+满减）
   - 直播费用：15%（自播+达人播）
   - 应急储备：5%

4. 活动复盘四步：
   - 目标回顾：实际vs预期差距
   - 数据分析：哪个渠道/时段效果最好
   - 问题诊断：哪里出了问题
   - 改进计划：下次优化方向""",
                title="活动策划要点",
                category="营销",
                source="运营手册"
            ),
        ]

        logger.info(f"加载了 {len(default_docs)} 篇默认知识文档")
        return default_docs
