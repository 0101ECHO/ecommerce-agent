# 电商运营 Agent 系统

> AI驱动的电商选品、定价、营销智能决策平台

## 🏗 项目架构

```
ecommerce-agent/
├── agents/                  # 三大核心Agent
│   ├── selection.py         # 选品Agent：品类分析、竞品监控、市场调研、选品推荐
│   ├── pricing.py           # 定价Agent：成本定价、竞品参考、动态调价、利润优化
│   └── marketing.py         # 营销Agent：文案生成、活动策划、受众分析、A/B测试
│
├── modules/                 # 支撑模块
│   ├── rag/                 # RAG知识库引擎
│   │   ├── engine.py        # 向量存储与语义检索
│   │   └── knowledge_loader.py # 知识文档加载器
│   ├── dashboard/           # 数据看板引擎
│   │   └── dashboard_engine.py # 销售趋势、品类分析、Agent状态
│   ├── mcp/                 # MCP数据接入
│   │   └── mcp_connector.py # 电商平台数据源连接器
│
├── api/                     # FastAPI后端
│   └── main.py              # REST API接口（含Agent调用、知识库、看板、MCP）
│
├── frontend/                # 前端界面
│   ├── templates/index.html # 数据看板+Agent管理界面
│   ├── static/css/style.css # 全局样式
│   ├── static/js/app.js     # 交互逻辑
│
├── config/                  # 配置模块
│   ├── settings.env         # 环境变量配置（需自行创建，勿提交）
│   └── __init__.py          # 配置加载
│
├── data/                    # 数据目录
│   ├── knowledge/           # 知识文档
│   ├── samples/             # 示例数据
│
├── tests/                   # 测试目录
├── requirements.txt         # Python依赖
├── start.py                 # 启动脚本
└── README.md                # 项目说明
```

## 🛠 技术栈

| 层级 | 技术 | 用途 |
|------|------|------|
| 后端框架 | FastAPI | REST API |
| LLM框架 | LangChain | Agent开发（ReAct模式） |
| 工作流引擎 | LangGraph | Agent编排 |
| 向量数据库 | ChromaDB | RAG检索 |
| 协议层 | MCP | 工具/数据接入 |
| 前端 | HTML + Chart.js | 数据看板 |
| 数据处理 | Pandas + NumPy | 数据分析 |

## 🚀 快速启动

### 0. 获取源码

```bash
git clone https://github.com/你的用户名/ecommerce-agent.git
cd ecommerce-agent
```

### 1. 安装依赖

建议使用 Python 3.10+ 虚拟环境：

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

国内下载缓慢时，可使用清华镜像源加速：

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2. 配置环境变量

仓库中**不包含**真实密钥文件（已被 `.gitignore` 排除）。请基于示例模板创建你自己的配置：

```bash
cp config/settings.env.example config/settings.env   # Windows: copy config\settings.env.example config\settings.env
```

编辑 `config/settings.env`，填入你自己的 `LLM_API_KEY`：

```env
# OpenAI 官方接口
LLM_PROVIDER=openai
LLM_MODEL=gpt-4
LLM_API_KEY=your-api-key-here
LLM_BASE_URL=https://api.openai.com/v1

# 国内模型（如 DeepSeek，兼容 OpenAI 接口，仅需修改 BASE_URL）
# LLM_PROVIDER=openai
# LLM_MODEL=deepseek-chat
# LLM_BASE_URL=https://api.deepseek.com/v1
# LLM_API_KEY=your-deepseek-key
```

> 安全提醒：切勿将真实的 `settings.env` 提交到远程仓库。API Key 属于敏感凭证，一旦泄露请立即在服务商后台重置。

### 3. 启动服务

```bash
python start.py
```

访问：
- **数据看板**: http://localhost:8000
- **API文档**: http://localhost:8000/api/docs

## 📡 API 接口概览

### 选品 Agent

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/agent/selection` | POST | LLM驱动的选品分析 |
| `/api/agent/selection/quick` | GET | 快速选品推荐 |
| `/api/selection/category_analysis` | GET | 品类趋势分析 |
| `/api/selection/competitor_monitor` | GET | 竞品监控 |
| `/api/selection/market_research` | GET | 市场调研 |
| `/api/selection/recommend` | GET | 选品推荐 |

### 定价 Agent

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/agent/pricing` | POST | LLM驱动的定价分析 |
| `/api/agent/pricing/quick` | GET | 快速定价建议 |
| `/api/pricing/cost_based` | GET | 成本定价法 |
| `/api/pricing/competitor_reference` | GET | 竞品参考定价 |
| `/api/pricing/dynamic` | GET | 动态调价策略 |
| `/api/pricing/profit_optimize` | GET | 利润优化 |

### 营销 Agent

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/agent/marketing` | POST | LLM驱动的营销策划 |
| `/api/agent/marketing/quick` | GET | 快速营销方案 |
| `/api/marketing/copywriting` | GET | 文案生成 |
| `/api/marketing/promotion` | GET | 活动策划 |
| `/api/marketing/audience` | GET | 受众分析 |
| `/api/marketing/ab_test` | GET | A/B测试建议 |

### 知识库 & 数据看板

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/knowledge/stats` | GET | 知识库统计 |
| `/api/knowledge/search` | POST | 知识检索 |
| `/api/knowledge/ask` | POST | 智能问答 |
| `/api/knowledge/add` | POST | 添加知识 |
| `/api/dashboard/summary` | GET | 看板总览 |
| `/api/dashboard/sales` | GET | 销售趋势 |
| `/api/mcp/sources` | GET | 数据源列表 |

## 🔧 开发说明

### 无LLM模式运行

系统支持**无LLM模式**运行——所有工具函数可独立调用，返回模拟数据。适合：
- 开发调试阶段
- 前端界面测试
- 演示展示

### LLM集成

配置好 `LLM_API_KEY` 后，Agent将使用LLM进行：
- 多步推理决策（ReAct模式）
- 自然语言理解和生成
- 工具调用编排

### 电商平台数据接入

通过 MCP 连接器接入真实电商平台数据：
- 淘宝/天猫（需要API密钥）
- 京东（需要API密钥）
- 拼多多（需要API密钥）
- 生意参谋（需要商家账号）

## 📝 核心痛点解决方案

| 痛点 | 解决方案 | 实现方式 |
|------|----------|----------|
| 选品决策依赖经验 | AI分析市场趋势+竞品数据+用户评价 | SelectionAgent + 多维数据分析工具 |
| 定价策略响应慢 | 动态定价，实时参考竞品和库存 | PricingAgent + 弹性定价模型 |
| 营销效率低 | 自动生成文案+活动方案+投放策略 | MarketingAgent + A/B测试框架 |

## 📜 License

本项目基于 [MIT License](./LICENSE) 开源，详见 [LICENSE](./LICENSE) 文件。
