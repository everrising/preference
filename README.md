# 用户性格与生活习惯分析系统

> 基于浏览器浏览记录和大模型的智能用户行为分析工具

## 📋 项目简介

这是一个基于Python和大模型的用户行为分析系统，通过爬取和分析用户的浏览器浏览记录，从而推断用户的性格特征、生活习惯和兴趣爱好。

### 核心功能

1. **浏览器历史记录爬取** - 支持 Chrome、Edge、Firefox 三大主流浏览器
2. **多维度统计分析** - 访问频率、时间分布、网站分类、关键词提取等
3. **大模型智能分析** - 基于LLM的深度性格分析、生活习惯评估、兴趣领域识别

---

## 🏗️ 项目结构

```
preference/
├── __init__.py           # 项目初始化文件
├── config.py               # 配置文件
├── main.py                 # 主程序入口
├── web_app.py              # Web应用模块（Flask服务器）
├── requirements.txt        # 依赖文件
├── README.md              # 项目文档
├── browser_history/       # 浏览器历史记录模块
│   ├── __init__.py
│   ├── chrome.py         # Chrome浏览器支持
│   ├── edge.py           # Edge浏览器支持
│   ├── firefox.py        # Firefox浏览器支持
│   └── manager.py         # 统一管理器
├── analyzer/              # 数据分析模块
│   ├── __init__.py
│   ├── statistics.py       # 统计分析器
│   ├── llm_analyzer.py      # 大模型分析器
│   ├── llm_client.py        # 大模型API客户端
│   └── html_generator.py    # HTML报告生成器
├── templates/             # Web界面模板
│   └── browser_select.html  # 浏览器选择页面
├── output/                # 输出目录（运行时自动创建）
└── utils/                 # 工具模块
    ├── __init__.py
    └── helpers.py         # 辅助函数
```

---

## 🚀 快速开始

### 环境要求

- Python 3.8+
- Windows / macOS / Linux

### 安装步骤

1. **克隆或下载项目**

```bash
cd d:\pythonproject\preference
```

2. **创建虚拟环境（推荐）**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **安装依赖**

```bash
pip install -r requirements.txt
```

### 基本使用

#### 方式一：Web界面模式（推荐，默认）

运行程序后将自动启动Web服务器并打开浏览器，提供友好的图形化操作界面。

```bash
python main.py
```

这将：
- 启动Flask Web服务器
- 自动打开浏览器访问 http://127.0.0.1:5000
- 显示浏览器选择页面，让您选择要分析的浏览器
- 提供可视化的参数配置界面
- 分析完成后自动生成并展示HTML报告

**Web界面功能：
- 🖥️ 直观的浏览器选择界面
- 📅 可自定义分析天数
- 🔧 支持配置大模型API参数
- 📊 实时显示分析进度
- 📄 一键查看可视化报告

**Web模式参数：**
```bash
# 指定端口
python main.py --port 8080

# 绑定所有网络接口
python main.py --host 0.0.0.0

# 不自动打开浏览器
python main.py --no-open-browser
```

#### 方式二：命令行模式

使用传统命令行方式运行分析。

```bash
python main.py --cli
```

这将：
- 自动检测可用的浏览器
- 获取最近30天的浏览记录
- 进行统计分析
- 使用模拟模式进行大模型分析（无需API密钥）
- 分析完成后自动打开HTML报告

#### 方式三：指定分析天数

```bash
# 分析最近7天的数据
python main.py --days 7

# 分析最近90天的数据
python main.py -d 90
```

#### 方式三：指定浏览器

```bash
# 只分析Chrome
python main.py --browsers chrome

# 分析Chrome和Edge
python main.py --browsers chrome,edge
```

#### 方式四：查看支持的API提供商

```bash
# 列出所有支持的API提供商
python main.py --list-providers
```

输出示例：
```
支持的API提供商:
  - openai: OpenAI (OpenAI官方API，支持GPT系列模型)
  - deepseek: 深度求索 (国产大模型，DeepSeek系列，性价比高)
  - qianwen: 阿里通义千问 (阿里巴巴出品，通义千问系列模型)
  - wenxin: 百度文心一言 (百度出品，文心一言（ERNIE）系列模型)
  - spark: 科大讯飞星火 (科大讯飞出品，星火大模型)
  - zhipu: 智谱清言 (智谱AI出品，GLM系列模型)
  - custom: 自定义API (自定义OpenAI兼容API)
```

#### 方式五：使用实际大模型API（多种提供商）

本系统支持多种大模型API提供商，包括国产大模型如DeepSeek、通义千问、文心一言、星火、智谱清言等。

##### 方法A：通过环境变量配置（推荐，无需每次输入）

```bash
# ========== OpenAI ==========
# Windows
set OPENAI_API_KEY=sk-xxxxxxxx
# macOS/Linux
export OPENAI_API_KEY=sk-xxxxxxxx

# ========== DeepSeek（国产，性价比高）==========
# Windows
set DEEPSEEK_API_KEY=sk-xxxxxxxx
# macOS/Linux
export DEEPSEEK_API_KEY=sk-xxxxxxxx

# ========== 阿里通义千问 ==========
# Windows
set DASHSCOPE_API_KEY=sk-xxxxxxxx
# macOS/Linux
export DASHSCOPE_API_KEY=sk-xxxxxxxx

# ========== 百度文心一言 ==========
# Windows
set WENXIN_API_KEY=sk-xxxxxxxx
# macOS/Linux
export WENXIN_API_KEY=sk-xxxxxxxx

# ========== 科大讯飞星火 ==========
# Windows
set SPARK_API_KEY=sk-xxxxxxxx
# macOS/Linux
export SPARK_API_KEY=sk-xxxxxxxx

# ========== 智谱清言 ==========
# Windows
set ZHIPU_API_KEY=sk-xxxxxxxx
# macOS/Linux
export ZHIPU_API_KEY=sk-xxxxxxxx
```

配置好环境变量后，运行程序：

```bash
# 使用默认提供商（默认是openai）
python main.py --use-api

# 指定使用DeepSeek
python main.py --use-api --provider deepseek

# 指定使用通义千问
python main.py --use-api --provider qianwen

# 指定使用文心一言
python main.py --use-api --provider wenxin

# 指定使用星火
python main.py --use-api --provider spark

# 指定使用智谱清言
python main.py --use-api --provider zhipu
```

##### 方法B：通过命令行参数直接配置（无需环境变量）

```bash
# 使用OpenAI
python main.py --use-api --provider openai --api-key sk-xxxx

# 使用DeepSeek
python main.py --use-api --provider deepseek --api-key sk-xxxx

# 使用通义千问
python main.py --use-api --provider qianwen --api-key sk-xxxx

# 使用自定义API（兼容OpenAI格式）
python main.py --use-api --provider custom \
    --api-key your-api-key \
    --base-url https://api.example.com/v1 \
    --model your-model-name
```

##### 方法C：指定模型和参数

```bash
# 使用DeepSeek，指定模型和参数
python main.py --use-api --provider deepseek \
    --model deepseek-chat \
    --temperature 0.7 \
    --max-tokens 4000

# 使用通义千问，指定更强大的模型
python main.py --use-api --provider qianwen \
    --model qwen-max \
    --temperature 0.5
```

#### 方式六：完整参数示例

```bash
python main.py \
    --days 30 \
    --browsers chrome,edge,firefox \
    --output ./results \
    --format all \
    --verbose
```

---

## 📊 功能详解

### 1. 浏览器历史记录爬取

#### 支持的浏览器

| 浏览器 | Windows | macOS | Linux |
|--------|---------|-------|-------|
| Chrome | ✅ | ✅ | ✅ |
| Edge | ✅ | ✅ | ✅ |
| Firefox | ✅ | ✅ | ✅ |

#### 数据提取的信息

- **URL** - 访问的完整网址
- **标题** - 网页标题
- **访问时间** - 精确到秒的时间戳
- **访问次数** - 该URL的总访问次数
- **域名** - 提取的主域名
- **浏览器** - 来源浏览器

#### 工作原理

由于浏览器运行时会锁定历史记录数据库，程序会：
1. 自动定位浏览器历史记录文件位置
2. 将数据库文件复制到临时目录
3. 从副本中读取数据
4. 分析完成后清理临时文件

### 2. 统计分析功能

#### 基础统计

- 总访问次数
- 访问域名数量
- 统计周期（天数）
- 日均访问量
- 总浏览时长估算

#### 域名分析

- **按访问次数排序的热门网站
- **按停留时间排序的网站
- **域名访问频率统计

#### 网站分类

系统内置15+网站分类：

| 分类 | 示例网站 |
|------|-----------|
| 搜索引擎 | Google, 百度, Bing |
| 社交媒体 | 微信, 微博, 知乎, Facebook |
| 新闻媒体 | 腾讯新闻, 网易新闻, 36氪 |
| 视频娱乐 | 抖音, B站, YouTube, Netflix |
| 购物电商 | 淘宝, 京东, 拼多多, Amazon |
| 教育学习 | Coursera, 网易云课堂, MOOC |
| 技术开发 | GitHub, StackOverflow, CSDN |
| 金融理财 | 东方财富, 雪球, 支付宝 |
| 旅游出行 | 携程, 飞猪, 12306 |
| 医疗健康 | 丁香园, 好大夫在线 |
| 游戏娱乐 | Steam, 网易游戏, 腾讯游戏 |
| 音乐音频 | 网易云音乐, QQ音乐 |
| 工具服务 | 翻译, 地图, 天气, 邮箱 |

#### 时间模式分析

- **小时分布** - 一天中各小时的访问量
- **星期分布** - 一周中各天的访问量
- **时间段分布** - 凌晨、早晨、上午、中午、下午、傍晚、晚上、深夜
- **工作/非工作时间** - 工作时间（周一至周五 9:00-18:00）vs 非工作时间

#### 关键词提取

- 从URL路径和查询参数中提取关键词
- 支持搜索关键词识别（如 `?q=xxx`, `?wd=xxx`）
- 自动拆分驼峰命名和下划线命名

### 3. 大模型智能分析

#### 分析维度

##### 性格特征分析（参考MBTI和大五人格）

| 维度 | 分析依据 |
|------|---------|
| 内向/外向 | 社交网站使用频率、互动类网站访问 |
| 思考/情感 | 内容偏好（理性分析 vs 情感内容） |
| 判断/知觉 | 访问时间规律性、计划类网站使用 |
| 开放性 | 内容多样性、探索类网站访问 |
| 尽责性 | 工作相关网站、学习类网站使用 |
| 情绪稳定性 | 心理健康相关网站、内容类型 |
| 宜人性 | 社交互动方式、帮助类网站使用 |

##### 生活习惯分析

| 维度 | 分析内容 |
|------|---------|
| 工作生活平衡 | 工作时间与非工作时间的访问模式 |
| 科技熟练度 | 技术网站、开发工具的使用频率 |
| 学习态度 | 教育类网站、知识平台的访问情况 |
| 娱乐偏好 | 视频、游戏、社交媒体的使用模式 |
| 购物习惯 | 电商网站访问频率、时间分布 |
| 健康意识 | 医疗健康类网站访问情况 |
| 社交活跃度 | 社交媒体使用频率、互动类型 |

##### 兴趣领域识别

- 自动识别用户最关注的3-5个兴趣领域
- 为每个领域提供：
  - 领域名称
  - 置信度评分（0-1）
  - 证据支持
  - 详细描述

##### 个性化建议

基于用户行为模式提供：
- 内容推荐方向
- 生活习惯建议
- 时间管理建议
- 学习提升建议

##### 风险提示

- 过度使用某些类型网站的风险
- 工作生活失衡的可能性
- 信息茧房风险（内容多样性不足）

#### 提示词系统

系统内置了精心设计的提示词：

**系统提示词** - 定义大模型的角色和任务：

> 你是一位专业的用户行为分析师和心理学家，擅长通过分析用户的网络浏览行为来推断其性格特征、生活习惯和兴趣爱好。

**分析原则**：
- 基于事实：所有推断必须有数据支持
- 保持客观：不进行价值判断
- 考虑上下文：结合访问时间、频率、内容类型综合分析
- 给出置信度：对不确定的推断要说明可能性程度

#### 模拟模式 vs API模式

| 特性 | 模拟模式 | API模式 |
|--------|---------|---------|
| 是否需要API密钥 | ❌ 不需要 | ✅ 需要 |
| 分析质量 | 基于规则的智能推断 | 大模型深度分析 |
| 适用场景 | 测试、演示、无API时 | 生产环境、深度分析 |
| 运行速度 | 极快 | 取决于API响应 |
| 费用 | 免费 | 需支付API费用 |

---

## ⚙️ 配置说明

### 大模型API提供商配置

本系统支持多种大模型API提供商，包括国产大模型。以下是各提供商的详细配置：

#### 各API提供商环境变量配置

| 提供商 | 环境变量名 | 默认Base URL | 默认模型 | 官方名称 |
|--------|-----------|--------------|---------|---------|
| **OpenAI** | `OPENAI_API_KEY` | `https://api.openai.com/v1` | `gpt-3.5-turbo` | OpenAI |
| **DeepSeek** | `DEEPSEEK_API_KEY` | `https://api.deepseek.com/v1` | `deepseek-chat` | 深度求索 |
| **通义千问** | `DASHSCOPE_API_KEY` | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen-plus` | 阿里通义千问 |
| **文心一言** | `WENXIN_API_KEY` | `https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop` | `ernie-3.5-turbo` | 百度文心一言 |
| **星火** | `SPARK_API_KEY` | `https://spark-api-open.xf-yun.com/v1` | `generalv3.5` | 科大讯飞星火 |
| **智谱清言** | `ZHIPU_API_KEY` | `https://open.bigmodel.cn/api/paas/v4` | `glm-4` | 智谱清言 |
| **自定义** | `CUSTOM_API_KEY` | 需指定 | 需指定 | 自定义API |

#### 各提供商支持的模型列表

| 提供商 | 推荐模型 | 说明 |
|--------|---------|------|
| **OpenAI** | `gpt-3.5-turbo` | 性价比高，适合日常使用 |
| | `gpt-4-turbo` | 更强大，更贵 |
| | `gpt-4o` | 最新多模态模型 |
| **DeepSeek** | `deepseek-chat` | 对话模型，性价比高 |
| | `deepseek-coder` | 代码专用模型 |
| **通义千问** | `qwen-turbo` | 快速响应 |
| | `qwen-plus` | 平衡性能和价格 |
| | `qwen-max` | 最高性能 |
| **文心一言** | `ernie-3.5-turbo` | 主流模型 |
| | `ernie-4.0` | 旗舰模型 |
| | `ernie-speed` | 轻量快速 |
| **星火** | `generalv3` | V3.0版本 |
| | `generalv3.5` | V3.5版本（推荐） |
| **智谱清言** | `glm-4` | 最新GLM-4模型 |
| | `glm-3-turbo` | 性价比高 |
| | `glm-4v` | 多模态模型 |

### 环境变量配置

#### Windows系统配置示例

```batch
# ========== OpenAI ==========
set OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx

# ========== DeepSeek（国产推荐）==========
set DEEPSEEK_API_KEY=sk-xxxxxxxx

# ========== 阿里通义千问 ==========
set DASHSCOPE_API_KEY=sk-xxxxxxxx

# ========== 百度文心一言 ==========
set WENXIN_API_KEY=sk-xxxxxxxx

# ========== 科大讯飞星火 ==========
set SPARK_API_KEY=sk-xxxxxxxx

# ========== 智谱清言 ==========
set ZHIPU_API_KEY=sk-xxxxxxxx

# ========== 其他配置 ==========
set HISTORY_DAYS=30
set DEFAULT_LLM_PROVIDER=deepseek
set USE_MOCK_MODE=False
```

#### macOS/Linux系统配置示例

```bash
# ========== OpenAI ==========
export OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx

# ========== DeepSeek（国产推荐）==========
export DEEPSEEK_API_KEY=sk-xxxxxxxx

# ========== 阿里通义千问 ==========
export DASHSCOPE_API_KEY=sk-xxxxxxxx

# ========== 百度文心一言 ==========
export WENXIN_API_KEY=sk-xxxxxxxx

# ========== 科大讯飞星火 ==========
export SPARK_API_KEY=sk-xxxxxxxx

# ========== 智谱清言 ==========
export ZHIPU_API_KEY=sk-xxxxxxxx

# ========== 其他配置 ==========
export HISTORY_DAYS=30
export DEFAULT_LLM_PROVIDER=deepseek
export USE_MOCK_MODE=False
```

#### 永久配置（推荐）

**Windows (PowerShell):**
```powershell
# 永久设置环境变量（当前用户）
[Environment]::SetEnvironmentVariable("DEEPSEEK_API_KEY", "sk-xxxxxxxx", "User")
[Environment]::SetEnvironmentVariable("DEFAULT_LLM_PROVIDER", "deepseek", "User")
```

**macOS (zsh):**
```bash
# 添加到 ~/.zshrc 文件
echo 'export DEEPSEEK_API_KEY=sk-xxxxxxxx' >> ~/.zshrc
echo 'export DEFAULT_LLM_PROVIDER=deepseek' >> ~/.zshrc
source ~/.zshrc
```

**Linux (bash):**
```bash
# 添加到 ~/.bashrc 文件
echo 'export DEEPSEEK_API_KEY=sk-xxxxxxxx' >> ~/.bashrc
echo 'export DEFAULT_LLM_PROVIDER=deepseek' >> ~/.bashrc
source ~/.bashrc
```

### 配置文件说明

`config.py` 中包含所有可配置参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `HISTORY_DAYS` | 30 | 分析最近多少天的历史记录 |
| `SAMPLE_RECORDS_LIMIT` | 50 | 提供给大模型的样本记录数 |
| `TOP_DOMAINS_LIMIT` | 20 | 统计时的域名数量限制 |
| `TIME_SPENT_THRESHOLD` | 1800 | 停留时间计算阈值（秒） |
| `DEFAULT_LLM_PROVIDER` | "openai" | 默认使用的API提供商 |
| `USE_MOCK_MODE` | True | 是否使用模拟模式（不调用实际API） |
| `OUTPUT_DIR` | "./output" | 输出目录 |
| `OUTPUT_FORMAT` | "json" | 输出格式（json/txt/html/all） |

### 命令行参数说明

#### 运行模式参数

| 参数 | 缩写 | 默认值 | 说明 |
|------|------|--------|------|
| `--cli` | - | False | 使用命令行模式（默认使用Web界面模式） |
| `--web` | - | True | 使用Web界面模式（默认） |
| `--port` | - | 5000 | Web服务器端口号 |
| `--host` | - | 127.0.0.1 | Web服务器绑定地址 |
| `--no-open-browser` | - | False | 不自动打开浏览器（Web模式下） |

#### 分析参数

| 参数 | 缩写 | 默认值 | 说明 |
|------|------|--------|------|
| `--days` | `-d` | 30 | 分析最近多少天的历史记录 |
| `--browsers` | `-b` | 全部可用 | 指定要分析的浏览器，多个用逗号分隔 |
| `--use-api` | - | False | 使用实际的大模型API（默认使用模拟模式） |
| `--provider` | `-p` | 配置文件中的默认值 | API提供商名称：openai, deepseek, qianwen, wenxin, spark, zhipu, custom |
| `--api-key` | - | 环境变量 | API密钥（如不指定，将从环境变量读取） |
| `--base-url` | - | 提供商默认值 | API基础URL（自定义API时必须指定） |
| `--model` | `-m` | 提供商默认模型 | 使用的模型名称 |
| `--temperature` | `-t` | 0.7 | 温度参数（0-2），越低越确定，越高越随机 |
| `--max-tokens` | - | 4000 | 最大输出token数 |

#### 输出参数

| 参数 | 缩写 | 默认值 | 说明 |
|------|------|--------|------|
| `--output` | `-o` | "./output" | 输出目录 |
| `--format` | `-f` | "json" | 输出格式：json, txt, html, all |
| `--no-save` | - | False | 不保存结果到文件 |
| `--verbose` | `-v` | False | 显示详细输出 |
| `--list-providers` | - | - | 列出所有支持的API提供商并退出 |

---

## 📁 输出格式

### 20个核心特点（Key Insights）

系统会从所有分析维度中提炼出**恰好20个核心特点**，按重要性排序。每个特点包含：

- **id**: 序号（1-20）
- **category**: 分类（性格特征/生活习惯/兴趣领域/综合洞察）
- **title**: 特点标题
- **content**: 详细描述
- **confidence**: 置信度（0-1）
- **evidence**: 支持证据列表

**特点分配**：
| 分类 | 数量 | 说明 |
|------|------|------|
| 性格特征 | 7个 | 内向/外向、思考/情感、判断/知觉、开放性、尽责性、情绪稳定性、宜人性 |
| 生活习惯 | 7个 | 工作生活平衡、科技熟练度、学习态度、娱乐偏好、购物习惯、健康意识、社交活跃度 |
| 兴趣领域 | 3个 | 最重要的3个兴趣领域 |
| 综合洞察 | 3个 | 从建议和风险中提炼的关键洞察 |

### HTML可视化报告（推荐）

使用 `--format html` 或 `--format all` 可以生成精美的可视化网页报告。

**特性**：
- 🎨 现代化UI设计，支持深色渐变主题
- 📋 顶部跳转索引，点击可快速跳转到对应特点
- 🔄 平滑滚动和动画效果
- 📊 统计数据卡片展示
- 📱 响应式设计，支持移动端
- ⬆️ 返回顶部按钮

**使用方式**：
```bash
# 仅生成HTML报告
python main.py --format html

# 生成所有格式（json + txt + html）
python main.py --format all

# 指定输出目录
python main.py --format html --output ./my_reports
```

**查看报告**：
生成的HTML文件可以直接用浏览器打开：
- Windows: 双击 `.html` 文件
- macOS/Linux: `open analysis_xxx.html` 或用浏览器打开

### JSON格式

分析结果会保存为结构化的JSON文件，包含：

```json
{
  "analysis_time": "2026-04-25T15:30:00",
  "config": {
    "days": 30,
    "browsers": ["chrome", "edge"],
    "mode": "mock"
  },
  "statistics": {
    "summary": {...},
    "domain_analysis": {...},
    "category_analysis": {...},
    "time_analysis": {...},
    "keyword_analysis": {...},
    "browser_analysis": {...}
  },
  "llm_analysis": {
    "summary": "...",
    "key_insights": [
      {
        "id": 1,
        "category": "性格特征",
        "title": "内向/外向倾向",
        "content": "...",
        "confidence": 0.85,
        "evidence": ["..."]
      }
    ],
    "personality": {...},
    "lifestyle": {...},
    "interests": [...],
    "recommendations": [...],
    "risk_warnings": [...]
  }
}
```

### 文本格式

同时生成易读的文本报告，包含：

- 统计摘要
- 大模型分析摘要
- 性格特征分析
- 生活习惯分析
- 兴趣领域分析
- 个性化建议
- 风险提示

---

## 🔧 高级用法

### 作为模块使用

可以将系统作为Python模块导入使用：

```python
from browser_history import BrowserHistoryManager
from analyzer import StatisticsAnalyzer, LLMAnalyzer
from config import Config

# 1. 获取历史记录
manager = BrowserHistoryManager()
print(f"可用浏览器: {manager.get_available_browsers()}")

history = manager.get_all_history(days=30)
print(f"获取到 {len(history)} 条记录")

# 2. 统计分析
stats_analyzer = StatisticsAnalyzer()
profile = stats_analyzer.analyze(history)
report = stats_analyzer.generate_report(profile)

# 3. 大模型分析
llm_analyzer = LLMAnalyzer(use_mock=True)
result = llm_analyzer.analyze(report, history[:50])

# 4. 查看结果
print(f"摘要: {result.summary}")
print(f"主要兴趣: {[i.name for i in result.interests]}")
```

### 自定义网站分类

可以在 `config.py` 中添加自定义分类：

```python
Config.CUSTOM_CATEGORIES = {
    '我的分类': [
        'example.com',
        'mysite.org'
    ]
}
```

### 扩展浏览器支持

可以通过继承基类来添加新的浏览器支持：

```python
from browser_history.chrome import ChromeHistory

class MyBrowserHistory(ChromeHistory):
    DEFAULT_PATHS = {
        'windows': r'path\to\history',
        'mac': 'path/to/history',
        'linux': 'path/to/history'
    }
```

---

## ⚠️ 注意事项

### 隐私保护

1. **账号密码登录系统** - 新增用户登录系统，保护您的分析数据
   - 密码使用安全哈希存储（Werkzeug PBKDF2算法）
   - 会话Token使用加密随机数生成，有效期24小时
   - 用户数据存储在本地JSON文件中，不会上传到任何服务器

2. **数据仅在本地处理** - 所有浏览记录数据仅在您的本地计算机上处理

3. **模拟模式不发送数据** - 默认的模拟模式完全在本地运行，不会向任何服务器发送数据

4. **API模式需注意** - 使用实际API时，统计摘要会发送给大模型服务商（不包含完整URL等敏感信息）

5. **自行负责数据安全** - 请妥善保管分析结果文件和用户数据文件，避免泄露个人隐私

### 登录系统说明

#### 首次使用

1. 启动程序后，浏览器会自动打开登录页面
2. 点击"注册新账号"按钮
3. 输入用户名（至少3个字符）和密码（至少6个字符）
4. 注册成功后会自动登录，即可开始使用

#### 后续使用

1. 启动程序后，输入用户名和密码登录
2. 登录成功后可以进行分析操作
3. 点击右上角的"登出"按钮可以退出登录

#### 安全特性

- 密码使用加盐哈希存储，无法从存储数据反推原始密码
- 会话Token每24小时过期，需要重新登录
- Cookie使用HttpOnly标志，防止XSS攻击
- 所有用户数据仅存储在本地 `users.json` 文件中

### 已知限制

1. **浏览器兼容性**
   - 浏览器必须完全关闭才能读取历史记录（某些浏览器可能在后台运行）
   - 某些企业版浏览器可能有自定义的历史记录存储位置
   - Firefox的配置文件路径可能因版本而异

2. **数据准确性**
   - 停留时间是估算值，基于相邻访问的时间差
   - 无法获取精确的页面停留时间（浏览器不跟踪鼠标活动等）
   - 网站分类基于域名匹配，可能存在误分类

3. **分析局限性**
   - 仅基于浏览行为，无法获取：
     - 实际页面内容（需要爬取网页内容）
     - 用户在页面上的具体操作
     - 隐私浏览模式的记录

### 浏览器锁定问题

如果浏览器正在运行，历史记录数据库会被锁定。解决方法：

1. **完全关闭浏览器** - 包括后台进程
2. **Windows任务管理器** - 结束所有浏览器进程
3. **等待几秒钟** - 让系统释放文件锁

---

## 🐛 常见问题

### Q1: 提示"未找到可用的浏览器历史记录"

**可能原因：**
- 浏览器正在运行，数据库被锁定
- 浏览器未安装或从未使用过
- 浏览器配置文件位置非标准位置

**解决方法：**
1. 完全关闭浏览器（包括后台进程）
2. 检查浏览器是否正常使用过（访问过一些网站）
3. 手动指定历史记录文件路径

### Q2: 使用API模式下分析结果不够准确

**可能原因：**
- 历史记录数量太少（建议至少100条以上）
- 统计周期太短（建议至少7天）
- 浏览行为本身不够典型

**解决方法：**
1. 增加分析天数 `--days 90`
2. 确保浏览器使用多个浏览器的数据
3. 检查是否有足够的多样化浏览行为

### Q3: 如何查看更深度分析？

**建议：**
1. 使用更长的统计周期（30-90天）
2. 合并多个浏览器的数据
3. 使用实际的大模型API（而非模拟模式）
4. 尝试不同的模型（如 `gpt-4` 获得更深入分析）

### Q4: 支持哪些大模型？

本系统支持**所有兼容OpenAI API格式**的大模型服务，包括国产大模型。

#### 内置支持的API提供商

| 提供商 | 类型 | 推荐模型 | 环境变量名 |
|--------|------|---------|-----------|
| **OpenAI** | 海外 | `gpt-3.5-turbo`, `gpt-4` | `OPENAI_API_KEY` |
| **DeepSeek** | 国产 | `deepseek-chat`, `deepseek-coder` | `DEEPSEEK_API_KEY` |
| **通义千问** | 国产 | `qwen-turbo`, `qwen-plus`, `qwen-max` | `DASHSCOPE_API_KEY` |
| **文心一言** | 国产 | `ernie-3.5-turbo`, `ernie-4.0` | `WENXIN_API_KEY` |
| **星火** | 国产 | `generalv3`, `generalv3.5` | `SPARK_API_KEY` |
| **智谱清言** | 国产 | `glm-3-turbo`, `glm-4` | `ZHIPU_API_KEY` |

#### 使用 `--list-providers` 查看完整列表

```bash
python main.py --list-providers
```

#### 使用自定义API

如果您有其他兼容OpenAI格式的API服务，可以使用 `--provider custom`：

```bash
python main.py --use-api --provider custom \
    --api-key your-api-key \
    --base-url https://api.example.com/v1 \
    --model your-model-name
```

### Q5: 分析结果可以信任吗？

**重要提示：

- **仅供参考** - 所有分析都是基于行为模式的推断
- **不是诊断** - 不能替代专业的心理评估
- **存在误差** - 浏览行为只是用户的一个方面

建议将分析结果作为自我了解自己的参考，而非绝对结论。

---

## 📝 更新日志

### v1.4.0 (2026-04-27)

- ✨ **重大更新**：新增用户登录系统，保护隐私安全
- ✅ 新增用户注册和登录功能
- ✅ 密码使用安全哈希存储（Werkzeug PBKDF2算法）
- ✅ 会话Token使用加密随机数生成，有效期24小时
- ✅ Cookie使用HttpOnly标志，防止XSS攻击
- ✅ 所有用户数据仅存储在本地JSON文件中
- ✅ 未登录用户无法访问分析功能和报告
- ✅ 登录页面显示用户信息和登出按钮

- ✨ **新增文件**：
  - `auth.py` - 用户认证模块
  - `templates/login.html` - 登录页面模板
  - `templates/register.html` - 注册页面模板

- ✅ 更新 `config.py` 添加安全密钥配置
- ✅ 更新 `web_app.py` 添加登录路由和保护
- ✅ 更新 `browser_select.html` 添加用户信息显示
- 📝 全面更新README文档，添加登录系统说明

### v1.3.0 (2026-04-27)

- ✨ **重大更新**：新增Web界面模式
- ✅ 启动程序后自动启动Flask Web服务器
- ✅ 自动打开浏览器访问Web界面
- ✅ 新增浏览器选择页面，让用户直观选择要分析的浏览器
- ✅ 支持可视化配置分析参数（天数、API设置等）
- ✅ 实时显示分析进度和统计数据
- ✅ 一键查看可视化HTML报告

- ✨ **新增功能**：自动打开HTML报告
- ✅ 命令行模式下，分析完成后自动在浏览器中打开HTML报告
- ✅ Web模式下，分析完成后可一键跳转查看报告

- ✅ 新增 `--cli` 参数，支持传统命令行模式
- ✅ 新增 `--web` 参数，指定使用Web界面模式（默认）
- ✅ 新增 `--port` 参数，自定义Web服务器端口
- ✅ 新增 `--host` 参数，自定义Web服务器绑定地址
- ✅ 新增 `--no-open-browser` 参数，禁止自动打开浏览器
- 📝 更新requirements.txt，添加Flask依赖
- 📝 全面更新README文档

### v1.2.0 (2026-04-25)

- ✨ **新增功能**：HTML可视化报告生成
- ✅ 支持 `--format html` 参数生成精美的网页报告
- ✅ 顶部跳转索引，点击可快速跳转到对应特点
- ✅ 现代化UI设计，支持深色渐变主题
- ✅ 统计数据卡片展示
- ✅ 响应式设计，支持移动端
- ✅ 返回顶部按钮
- ✅ 平滑滚动和动画效果

- ✨ **新增功能**：20个核心特点限制
- ✅ 大模型提示词更新，要求恰好生成20个核心特点
- ✅ 新增 `KeyInsight` 数据类，包含分类、标题、内容、置信度、证据
- ✅ 特点分类：性格特征(7个) + 生活习惯(7个) + 兴趣领域(3个) + 综合洞察(3个)
- ✅ 所有特点按重要性排序展示

- ✅ 更新 `LLMAnalysisResult` 数据类，新增 `key_insights` 字段
- ✅ 更新 `result_to_dict` 函数，支持 `key_insights` 序列化
- ✅ 更新模拟分析函数，自动生成20个核心特点
- ✅ 更新API调用解析逻辑，支持解析 `key_insights`
- 📝 全面更新README文档

### v1.1.0 (2026-04-25)

- ✨ **重大更新**：支持多种大模型API提供商
- ✅ 新增对国产大模型的支持：DeepSeek、通义千问、文心一言、星火、智谱清言
- ✅ 新增 `--provider` 参数，支持在命令行指定API提供商
- ✅ 新增 `--list-providers` 参数，列出所有支持的API提供商
- ✅ 新增 `--api-key`、`--base-url`、`--model` 等参数
- ✅ 新增 `--temperature`、`--max-tokens` 参数
- ✅ 重构大模型调用框架，使用统一的OpenAI兼容接口
- ✅ 改进配置系统，支持多提供商的环境变量配置
- 📝 更新README文档，添加详细的多API配置说明

### v1.0.0 (2026-04-25)

- ✨ 初始版本发布
- ✅ 支持 Chrome、Edge、Firefox 三大浏览器
- ✅ 多维度统计分析
- ✅ 大模型智能分析（支持模拟模式和API模式）
- ✅ JSON和文本格式输出
- ✅ 命令行参数支持
- ✅ 完整的配置系统

---

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进这个项目。

### 开发环境设置

```bash
# 克隆项目
git clone <repository-url>
cd preference

# 创建开发依赖
pip install -r requirements.txt
pip install pytest pylint

# 运行测试
pytest tests/

# 代码检查
pylint browser_history/ analyzer/ utils/
```

### 代码规范

- 遵循PEP 8代码风格
- 使用类型注解
- 编写文档字符串
- 保持代码简洁可读

---

## 📄 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

---

## 📧 联系方式

如有问题或建议，欢迎通过以下方式联系：

- 提交 Issue
- 发送 Pull Request

---

## 🙏 致谢

感谢所有贡献者和用户的支持！

---

**免责声明**：本工具仅供学习和研究使用。使用本工具即表示您同意：
1. 仅在您自己的数据上使用
2. 不会将分析结果用于任何非法目的
3. 理解分析结果仅供参考，不构成任何专业建议
4. 对使用本工具产生的任何后果自行负责

---

*最后更新：2026年4月27日 v1.4.0*
