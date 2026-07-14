# 办公自动化助手

基于 LangChain 框架构建的智能办公自动化助手，集成阿里云通义千问大语言模型，通过自然语言交互实现文件读取、数据分析、网页抓取、报告生成和数学计算五大核心功能。

## 功能特性

- 📄 **文件读取**：支持 txt、csv、xlsx 等格式文件内容读取
- 📊 **数据分析**：对 CSV/Excel 数据进行汇总统计、相关性分析和条件筛选
- 🌐 **网页抓取**：抓取指定网页内容并提取文本信息
- 📝 **报告生成**：将分析结果或特定内容生成 Markdown 格式报告
- 🧮 **数学计算**：支持复杂数学表达式计算

## 技术栈

- **后端框架**：FastAPI + Uvicorn
- **LLM 框架**：LangChain 1.3（Agent 工具调用、流程编排）
- **大语言模型**：阿里云百炼 Qwen3.7-plus
- **数据处理**：Pandas、BeautifulSoup4
- **文档解析**：OpenPyXL、python-docx
- **参数校验**：Pydantic
- **环境配置**：python-dotenv
- **前端**：HTML/CSS/JavaScript

## 项目结构

```
office-automation-agent/
├── main.py              # FastAPI 应用入口
├── config.py            # 配置管理
├── requirements.txt     # 依赖列表
├── .env                 # 环境变量配置
├── src/
│   ├── agent.py         # LangChain Agent 核心逻辑
│   └── tools.py         # 工具定义
├── static/
│   └── index.html       # 前端页面
└── input/               # 输入文件目录
```

## 快速开始

### 环境要求

- Python 3.10+
- 阿里云百炼 API Key（需开通通义千问模型）

### 安装依赖

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境（Windows）
venv\Scripts\activate

# 安装依赖（使用国内镜像）
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 配置环境变量

编辑 `.env` 文件：

```env
DASHSCOPE_API_KEY=your_aliyun_api_key
LLM_MODEL=qwen3.7-plus
```

### 启动应用

```bash
# 开发模式（热重载）
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# 生产模式
uvicorn main:app --host 0.0.0.0 --port 8000
```

启动后访问 **http://localhost:8000** 即可使用应用。

## API 接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/` | GET | 前端页面 |
| `/api/chat` | POST | 聊天接口 |
| `/api/upload` | POST | 文件上传 |
| `/api/tools` | GET | 获取工具列表 |
| `/api/health` | GET | 健康检查 |

## 使用示例

```bash
# 示例1：计算数学表达式
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user1", "message": "帮我计算 (150 + 200) * 3 / 5"}'

# 示例2：读取文件
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user1", "message": "帮我读取 input/test_text.txt 文件"}'
```

## 配置说明

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| DASHSCOPE_API_KEY | - | 阿里云百炼 API Key |
| LLM_MODEL | qwen3.7-plus | 大语言模型名称 |
| LLM_BASE_URL | https://dashscope.aliyuncs.com/compatible-mode/v1 | API 基础 URL |

## 许可证

MIT License
