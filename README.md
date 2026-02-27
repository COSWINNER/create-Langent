# Langent - AI Agent 项目脚手架【beta】

一个用于快速创建基于 LangGraph 和 LangChain 的 AI Agent 项目的脚手架工具。

## 功能特性

- 🚀 快速创建标准化的 AI Agent 项目
- ⚡ 使用 [uv](https://docs.astral.sh/uv/) 进行极速依赖管理
- 📦 自动创建和管理 Python 虚拟环境
- 📝 支持交互式和配置文件两种创建方式
- 🎨 基于 Jinja2 的灵活模板系统
- 🔧 支持多种 LLM 提供商（OpenAI、Anthropic、豆包、DeepSeek、ModelScope、OpenRouter）
- 📊 统一的配置管理
- 🐳 开箱即用的 Docker 支持

## 安装

### 为什么选择 uv？

[uv](https://docs.astral.sh/uv/) 是一个极速的 Python 包管理器，由 Astral (Ruff 的开发者) 开发：

- ⚡ **速度极快** - 比 pip 快 10-100 倍
- 🔧 **一体化工具** - 替代 pip、pip-tools、virtualenv 等多个工具
- 📦 **自动管理虚拟环境** - 无需手动创建和激活
- 🔒 **可靠的依赖解析** - 更好的依赖冲突解决
- 🎯 **现代设计** - 原生支持 pyproject.toml

### 环境要求

- Python >= 3.9
- [uv](https://docs.astral.sh/uv/) - Python 包管理器

### 安装脚手架

```bash
# 使用 uv sync 安装（推荐）
uv sync

# 或使用传统 pip
pip install -e .
```

## 快速开始

### 方式一：使用示例配置

```bash
# 最小配置
uv run python -m langent create --config langent/examples/minimal.json --output my_agent

# 高级配置（多工具）
uv run python -m langent create --config langent/examples/advanced.json --output my_agent
```

### 方式二：交互式创建

```bash
# 交互式输入项目信息
uv run python -m langent create

# 交互式创建，并指定项目父目录（项目将生成在 父目录/project_slug/ 下）
uv run python -m langent create -o ./my_projects
```

> **提示**: 如果你已经激活了虚拟环境（`source .venv/bin/activate`），可以直接使用 `python -m langent create`。

按照提示输入项目信息，即可生成项目。

**说明：**
- 在交互式模式下，使用 `-o, --output PATH` 指定**项目父目录**，项目将生成在 `父目录/项目标识/` 下
- 如果不指定 `-o`，项目默认生成在当前目录下

### 方式三：命令行参数创建

```bash
uv run python -m langent create \
  --name "My Agent" \
  --slug my_agent \
  --author "Your Name" \
  --python-version 3.12
```

> **注意**：LLM 提供商和模型不需要在脚手架时指定，生成的项目中包含默认配置文件 `config/llm/agents/default.json`，可直接修改。

## 配置选项

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| `project_name` | "My Agent" | 项目显示名称 |
| `project_slug` | "my_agent" | 项目标识（用于目录名） |
| `project_desc` | "" | 项目描述 |
| `author` | "" | 作者名称 |
| `email` | "" | 作者邮箱 |
| `http_port` | 8000 | HTTP 服务端口 |
| `enable_docker` | false | 是否启用 Docker 支持 |
| `python_version` | "3.12" | Python 版本 |

## 命令参考

### `create` - 创建项目

```bash
uv run python -m langent create [OPTIONS]
```

**选项：**
- `-c, --config PATH` - 从配置文件创建
- `-o, --output PATH` - 指定输出目录
- `--overwrite` - 覆盖已存在的文件
- `-i, --interactive` - 交互式输入（默认启用）
- `--name TEXT` - 项目名称
- `--slug TEXT` - 项目标识
- `-d, --description TEXT` - 项目描述
- `-a, --author TEXT` - 作者名称
- `--email TEXT` - 作者邮箱
- `-p, --port INT` - HTTP 端口
- `--docker` - 启用 Docker 支持
- `--python-version TEXT` - Python 版本（默认: 3.12）

### `validate` - 验证配置

```bash
uv run python -m langent validate CONFIG_FILE
```

验证配置文件的格式和内容是否正确。

### `list` - 列出模板

```bash
uv run python -m langent list
```

列出所有可用的模板文件。

### `info` - 显示信息

```bash
uv run python -m langent info
```

显示脚手架的版本信息和配置。

## 生成的项目结构

```
my_agent/
├── .gitignore                         # Git 忽略配置（模板生成）
├── .env.example                       # 环境变量示例（模板生成）
├── config/                            # 配置文件（模板生成）
│   └── llm/
│       ├── providers.json             # 提供商配置
│       └── agents/
│           ├── default.json           # 默认智能体配置
│           └── vl_agent.json          # 视觉智能体配置
├── docs/                              # 文档目录（模板生成）
│   └── 智能体开发通用指南.md
├── src/                               # 源代码目录
│   ├── __init__.py                    # 包初始化（从 common 复制）
│   ├── main.py                        # FastAPI 服务入口（模板生成）
│   ├── agents/                        # Agent 模块（模板生成）
│   │   ├── __init__.py
│   │   ├── agent.py                   # Agent 构建函数
│   │   ├── base.py                    # BaseAgent 基类
│   │   ├── registry.py                # Agent 注册表
│   │   ├── agent_builder.py           # Agent 构建器
│   │   ├── default_agent.py           # 默认 Agent 实现
│   │   └── vl_agent.py                # 视觉 Agent 示例
│   ├── core/                          # 核心基础设施（从 common 复制）
│   │   ├── __init__.py
│   │   ├── context.py                 # 请求上下文管理
│   │   ├── config.py                  # 配置管理
│   │   └── headers.py                 # 请求头工具
│   ├── llm/                           # LLM 提供商抽象层（从 common 复制）
│   │   ├── __init__.py
│   │   ├── factory.py                 # LLM 工厂
│   │   └── providers/                 # 提供商实现
│   │       ├── __init__.py
│   │       ├── base.py
│   │       ├── openai.py
│   │       └── anthropic.py
│   ├── middleware/                     # 中间件模块（模板生成）
│   │   ├── __init__.py
│   │   ├── logging_middleware.py
│   │   └── state_middleware.py
│   ├── storage/                       # 存储层（从 common 复制）
│   │   ├── __init__.py
│   │   ├── database/                  # 数据库连接
│   │   │   ├── __init__.py
│   │   │   ├── db.py
│   │   │   └── shared/
│   │   │       ├── __init__.py
│   │   │       └── model.py
│   │   ├── memory/                    # 内存状态持久化
│   │   │   ├── __init__.py
│   │   │   └── memory_saver.py
│   │   └── s3/                        # S3 存储
│   │       ├── __init__.py
│   │       └── s3_storage.py
│   ├── tools/                         # 工具模块（模板生成）
│   │   ├── __init__.py
│   │   ├── time_tools.py
│   │   ├── calculator.py
│   │   ├── file_reader.py
│   │   └── web_search.py
│   └── utils/                         # 工具模块（从 common 复制）
│       ├── __init__.py
│       ├── error/                     # 错误分类与处理
│       │   ├── __init__.py
│       │   ├── classifier.py
│       │   ├── codes.py
│       │   ├── exceptions.py
│       │   ├── patterns.py
│       │   └── test_classifier.py
│       ├── file/                      # 文件处理工具
│       │   ├── __init__.py
│       │   └── file.py
│       ├── helper/                    # 辅助函数
│       │   ├── __init__.py
│       │   ├── agent_helper.py
│       │   └── graph_helper.py
│       ├── log/                       # 日志系统
│       │   ├── __init__.py
│       │   ├── common.py
│       │   ├── config.py
│       │   ├── err_trace.py
│       │   ├── loop_trace.py
│       │   ├── node_log.py
│       │   ├── parser.py
│       │   └── write_log.py
│       ├── messages/                  # 消息协议
│       │   ├── client.py
│       │   └── server.py
│       └── runnable/                  # Runnable 封装
│           ├── __init__.py
│           └── wrapper.py
├── scripts/                           # 运行脚本（模板生成）
│   ├── setup.sh
│   ├── local_run.sh
│   └── http_run.sh
├── pyproject.toml                     # Python 项目配置和依赖（模板生成）
├── README.md                          # 项目说明（模板生成）
└── GUIDE.md                           # 使用指南（模板生成）
```

**说明：**
- **模板生成**：基于 Jinja2 模板渲染，支持变量替换
- **从 common 复制**：直接复制自 `langent/templates/common/` 目录的通用框架代码

启用 Docker 时还会额外生成：
- `Dockerfile` - Docker 镜像构建文件
- `docker-compose.yml` - Docker Compose 编排文件
- `.dockerignore` - Docker 忽略配置

## 依赖管理

生成的项目使用 [uv](https://docs.astral.sh/uv/) 进行依赖管理，通过 `pyproject.toml` 定义依赖：

### 项目配置 (pyproject.toml)

```toml
[project]
name = "my_agent"
version = "0.1.0"
requires-python = "==3.12"

dependencies = [
    # Web 框架
    "fastapi>=0.115.0",
    "uvicorn[standard]>=0.30.0",
    "starlette>=0.45.0",
    # LLM 框架
    "langchain>=1.0.0",
    "langchain-core>=0.3.0",
    "langchain-openai>=0.2.0",
    "langchain-anthropic>=0.2.0",
    "langgraph>=1.0.0",
    "langgraph-checkpoint>=1.0.0",
    "langgraph-checkpoint-postgres>=2.0.0",
    "langgraph-checkpoint-sqlite>=2.0.0",
    "aiosqlite>=0.20.0",
    "openai>=1.50.0",
    # 数据库
    "sqlalchemy>=2.0.0",
    "psycopg[binary]>=3.0.0",
    "psycopg-pool>=3.0.0",
    # 数据验证
    "pydantic>=2.0.0",
    "pydantic-core>=2.0.0",
    "pydantic-settings>=2.0.0",
    "pyyaml>=6.0",
    # HTTP 客户端
    "httpx>=0.27.0",
    "requests>=2.32.0",
    # 工具库
    "python-dotenv>=1.0.0",
    "tenacity>=9.0.0",
    "orjson>=3.10.0",
    "ormsgpack>=1.8.0",
    "typing-extensions>=4.12.0",
    "pytz>=2023.3.0",
    # 文件处理
    "chardet>=5.0.0",
    "openpyxl>=3.1.0",
    "python-pptx>=1.0.0",
    "docx2python>=3.5.0",
    "pypdf>=6.0.0",
    "pillow>=10.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.23.0",
    "pytest-cov>=5.0.0",
]
```

> **注意**：生成的项目中 `requires-python` 使用精确匹配（`==`），即绑定到脚手架创建时指定的 Python 版本。

### 安装依赖

```bash
# 安装所有依赖（自动创建虚拟环境）
uv sync

# 包含开发依赖
uv sync --extra dev
```

### 添加新依赖

```bash
# 添加运行时依赖
uv add package_name

# 添加开发依赖
uv add --dev package_name

# 指定版本
uv add "package_name>=1.0.0"
```

## LLM 提供商

生成的项目支持**任何兼容 OpenAI 或 Anthropic 接口协议的 LLM 提供商**，无需修改代码即可自定义接入。

### 内置支持

项目开箱即用支持以下提供商：

| 提供商 | 协议类型 | 模型示例 |
|--------|---------|----------|
| `openai` | OpenAI 协议 | `gpt-4o`, `gpt-4o-mini`, `o3-mini` |
| `anthropic` | Anthropic 协议 | `claude-3-5-sonnet`, `claude-3-5-haiku` |
| `doubao` | OpenAI 兼容协议 | `doubao-pro-32k`, `doubao-pro-128k`, `doubao-lite-32k` |
| `deepseek` | OpenAI 兼容协议 | `deepseek-chat`, `deepseek-coder`, `deepseek-reasoner` |
| `modelscope` | OpenAI 兼容协议 | `Qwen/Qwen3-235B-A22B-Instruct-2507`, `Qwen/Qwen2.5-72B-Instruct` |
| `openrouter` | OpenAI 兼容协议 | `z-ai/glm-4.6v` |

### 自定义接入

要接入其他兼容协议的 LLM 提供商（如通义千问、智谱、月之暗面等），只需在 `config/llm/providers.json` 中添加配置：

**OpenAI 兼容协议示例：**
```json
{
  "custom_provider": {
    "type": "openai",
    "base_url": "https://api.example.com/v1",
    "api_key_env": "CUSTOM_API_KEY",
    "models": ["custom-model-1", "custom-model-2"]
  }
}
```

**Anthropic 兼容协议示例：**
```json
{
  "custom_provider": {
    "type": "anthropic",
    "base_url": "https://api.example.com",
    "api_key_env": "CUSTOM_API_KEY",
    "models": ["custom-model-1"]
  }
}
```

**配置说明：**
- `type`: 协议类型（`"openai"` 或 `"anthropic"`）
- `base_url`: LLM 服务的 API 地址
- `api_key_env`: API 密钥的环境变量名（可选）
  - 如果指定了 `api_key_env`，系统将优先从该环境变量读取 API Key
  - 例如配置 `"api_key_env": "CUSTOM_API_KEY"`，则需要在环境变量中设置 `export CUSTOM_API_KEY=your_key`
  - 如果不指定，系统将按优先级查找：提供商特定变量（如 `OPENAI_API_KEY`）→ 通用变量（`LLM_API_KEY`）
- `models`: 该提供商支持的模型列表

然后在 Agent 配置中指定该提供商即可使用。

## 后续步骤

生成项目后：

1. 进入项目目录：
   ```bash
   cd my_agent
   ```

2. 安装依赖（自动创建虚拟环境）：
   ```bash
   uv sync
   ```

3. 配置环境变量（复制 `.env.example` 为 `.env` 并填写实际值）：
   ```bash
   cp .env.example .env

   # 方式一：使用通用变量（适用于单个 LLM 提供商场景）
   # LLM_API_KEY=your_api_key
   # LLM_BASE_URL=your_base_url

   # 方式二：使用提供商特定的变量（推荐，支持多提供商）
   # OPENAI_API_KEY=your_openai_key
   # ANTHROPIC_API_KEY=your_anthropic_key
   # DOUBAO_API_KEY=your_doubao_key
   # DEEPSEEK_API_KEY=your_deepseek_key
   # MODELSCOPE_API_KEY=your_modelscope_key
   # OPENROUTER_API_KEY=your_openrouter_key

   # 方式三：自定义环境变量名（通过 providers.json 配置 api_key_env）
   # 例如在 providers.json 中配置 "api_key_env": "CUSTOM_API_KEY"
   # CUSTOM_API_KEY=your_custom_key

   # 数据库（可选）
   # DB_TYPE=sqlite
   # SQLITE_PATH=./memory.db
   # PGDATABASE_URL=postgresql://user:pass@host:port/db

   # S3 存储（可选）
   # BUCKET_NAME=your_bucket_name
   # BUCKET_ENDPOINT_URL=your_s3_endpoint
   ```

   **API Key 优先级：** 配置文件中 `api_key_env` 指定的变量 > 提供商特定变量 > 通用变量

4. 修改 Agent 配置（编辑 `config/llm/agents/default.json` 设置 LLM 提供商和模型）

5. 运行项目：
   ```bash
   # 同步执行模式（推荐）
   uv run python src/main.py -m flow

   # 流式执行模式
   uv run python src/main.py -m agent

   # 或使用脚本
   bash scripts/local_run.sh -m flow
   ```

6. 启动 HTTP 服务：
   ```bash
   # 使用 uv run（推荐）
   uv run python src/main.py -m http -p 8000

   # 或使用脚本
   bash scripts/http_run.sh -p 8000
   ```

## API 端点

生成的 HTTP 服务提供以下端点：

| 端点 | 方法 | 说明 |
|------|------|------|
| `/run` | POST | 同步执行接口 |
| `/stream_run` | POST | SSE 流式执行接口 |
| `/cancel/{run_id}` | POST | 取消执行接口 |
| `/agents` | GET | 列出所有可用的智能体 |
| `/llm/providers` | GET | 列出所有可用的 LLM 提供商 |
| `/llm/models` | GET | 列出所有可用的 LLM 模型 |
| `/health` | GET | 健康检查 |
| `/graph_parameter` | GET | 获取图的出入参 Schema |

### 请求示例

```bash
# 同步执行
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "type": "query",
    "session_id": "test-session",
    "content": {
      "query": {
        "prompt": [
          {"type": "text", "content": {"text": "你好"}}
        ]
      }
    }
  }'

# 流式执行
curl -X POST http://localhost:8000/stream_run \
  -H "Content-Type: application/json" \
  -d '{
    "type": "query",
    "session_id": "test-session",
    "content": {
      "query": {
        "prompt": [
          {"type": "text", "content": {"text": "介绍一下自己"}}
        ]
      }
    }
  }'

# 指定特定 Agent 执行
curl -X POST "http://localhost:8000/run?agent_name=vl_agent" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "query",
    "session_id": "test-session",
    "content": {
      "query": {
        "prompt": [
          {"type": "text", "content": {"text": "描述这张图片"}},
          {"type": "image", "content": {"image_data": {"url": "https://example.com/image.jpg"}}}
        ]
      }
    }
  }'

# 列出所有智能体
curl http://localhost:8000/agents

# 健康检查
curl http://localhost:8000/health
```

### 请求体格式

请求体遵循统一的消息协议，支持多模态输入：

| 字段 | 类型 | 说明 |
|------|------|------|
| `type` | string | 消息类型，默认 `"query"` |
| `session_id` | string | 会话 ID，用于上下文管理 |
| `content.query.prompt` | array | 消息块数组，支持多种类型 |

**支持的消息块类型：**
- `text` - 纯文本：`{"type": "text", "content": {"text": "..."}}`
- `image` - 图片：`{"type": "image", "content": {"image_data": {"url": "..."}}}`
- `file` - 文件：`{"type": "file", "content": {"file_data": {"url": "..."}}}`
- `audio` - 音频：`{"type": "audio", "content": {"audio_data": {"base64": "..."}}}`
- `video` - 视频：`{"type": "video", "content": {"video_data": {"base64": "..."}}}`

## 环境变量说明

| 变量名 | 说明 |
|--------|------|
| `WORKSPACE_PATH` | 工作区路径（默认当前目录） |
| `PROJECT_ENV` | 环境标识：`DEV` 开启自动重载 |
| `LLM_API_KEY` | 通用 LLM API 密钥（作为后备选项） |
| `LLM_BASE_URL` | 通用 LLM Base URL |
| `OPENAI_API_KEY` | OpenAI API 密钥 |
| `ANTHROPIC_API_KEY` | Anthropic API 密钥 |
| `DOUBAO_API_KEY` | 豆包 API 密钥 |
| `DEEPSEEK_API_KEY` | DeepSeek API 密钥 |
| `MODELSCOPE_API_KEY` | ModelScope 魔搭社区 API 密钥 |
| `OPENROUTER_API_KEY` | OpenRouter API 密钥 |
| `DB_TYPE` | 数据库类型：`postgres` 或 `sqlite`（默认：内存存储） |
| `PGDATABASE_URL` | PostgreSQL 连接字符串（可选） |
| `SQLITE_PATH` | SQLite 数据库文件路径（可选，默认：`./memory.db`） |
| `AGENT_NAME` | 默认 Agent 名称（可选） |
| `LOG_LEVEL` | 日志级别：DEBUG/INFO/WARNING/ERROR（可选） |
| `BUCKET_NAME` | S3 桶名称（可选） |
| `BUCKET_ENDPOINT_URL` | S3 端点 URL（可选） |
| `AWS_ACCESS_KEY_ID` | AWS 访问密钥（可选） |
| `AWS_SECRET_ACCESS_KEY` | AWS 密钥（可选） |

**API Key 优先级：** `api_key_env` 指定的变量 > 提供商特定变量 > 通用变量（`LLM_API_KEY`）

## Agent 配置

生成的项目支持在 `config/llm/agents/` 目录下配置 Agent。默认生成的 `default.json` 配置如下：

```json
{
  "agent_name": "default",
  "description": "默认助手",
  "llm": {
    "provider": "modelscope",
    "model": "Qwen/Qwen3-235B-A22B-Instruct-2507",
    "temperature": 0.7,
    "max_tokens": 10000,
    "top_p": 0.9,
    "timeout": 600
  },
  "max_messages": 40,
  "system_prompt": "你是一个友好的 AI 助手。请用简洁、友好、专业的语言回答用户的问题。",
  "enabled": true
}
```

### 配置项说明

| 配置项 | 说明 |
|--------|------|
| `agent_name` | Agent 标识名称 |
| `description` | Agent 描述 |
| `llm.provider` | LLM 提供商名称（对应 `providers.json` 中的配置） |
| `llm.model` | 使用的模型名称 |
| `llm.temperature` | 温度参数（0-2） |
| `llm.max_tokens` | 最大输出 token 数 |
| `llm.top_p` | Top-P 采样参数 |
| `llm.timeout` | 请求超时时间（秒） |
| `max_messages` | 消息窗口大小，保留最近 N 条消息（建议 20-200） |
| `system_prompt` | 系统提示词 |
| `enabled` | 是否启用该 Agent |

## 多智能体支持

可以在 `config/llm/agents/` 目录下创建多个 JSON 配置文件。生成的项目默认包含两个 Agent 配置：

- `default.json` - 默认文本对话助手
- `vl_agent.json` - 多模态视觉理解助手

**自定义 Agent 示例：**

```json
{
  "agent_name": "coder",
  "description": "代码助手",
  "enabled": true,
  "llm": {
    "provider": "anthropic",
    "model": "claude-3-5-sonnet",
    "temperature": 0.3,
    "max_tokens": 16000,
    "top_p": 0.9,
    "timeout": 600
  },
  "max_messages": 100,
  "system_prompt": "你是一个专业的编程助手。"
}
```

通过环境变量 `AGENT_NAME` 切换默认 Agent：`export AGENT_NAME=coder`

也可以在 API 调用时通过 `agent_name` 查询参数或请求体字段指定 Agent。

## 运行模式

生成的项目支持三种运行模式：

| 模式 | 命令 | 说明 |
|------|------|------|
| `http` | `uv run python src/main.py -m http -p 8000` | 启动 HTTP 服务，提供 REST API |
| `flow` | `uv run python src/main.py -m flow [-i '输入']` | 同步执行一次对话，输出结果 |
| `agent` | `uv run python src/main.py -m agent` | 流式执行，逐块输出消息 |

## 开发

### 本地开发

```bash
# 克隆仓库
git clone <repository-url>
cd create-langent

# 安装脚手架及其依赖（自动创建虚拟环境）
uv sync

# 安装开发依赖
uv sync --extra dev

# 运行脚手架
uv run python -m langent create --help

# 或者激活虚拟环境后直接使用 python
source .venv/bin/activate
python -m langent create --help
```

> **重要提示**:
> - 使用 `uv sync` 安装项目及依赖后，需要使用 `uv run` 来运行命令
> - 或者激活虚拟环境：`source .venv/bin/activate`（Linux/Mac）或 `.venv\Scripts\activate`（Windows）
> - 不要直接使用系统的 `python` 命令，它无法访问虚拟环境中的依赖

### 添加新模板

1. 在 `langent/templates/base/` 下添加模板文件
2. 使用 `.jinja2` 扩展名
3. 在模板中使用变量：`{{ VARIABLE_NAME }}`

### 添加通用文件

将不需要模板处理的通用文件放在 `langent/templates/common/` 目录下，这些文件会被直接复制到生成的项目中。

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
