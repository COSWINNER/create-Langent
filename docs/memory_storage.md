# 记忆模块存储指南

本文档介绍 Agent 脚手架中记忆模块的三种存储方式：内存存储、PostgreSQL 和 SQLite。

## 概述

记忆模块（Memory Module）负责持久化 Agent 的对话状态和检查点（checkpoint）。根据部署环境和需求，可以选择不同的存储后端：

| 存储方式 | 适用场景 | 数据持久化 | 性能 | 配置复杂度 |
|---------|---------|-----------|------|-----------|
| 内存存储 | 开发测试、临时运行 | 进程退出后丢失 | 最高 | 无需配置 |
| SQLite | 单机部署、轻量级应用 | 文件持久化 | 高 | 简单 |
| PostgreSQL | 生产环境、高并发 | 数据库持久化 | 高 | 较复杂 |

## 快速配置

通过环境变量 `DB_TYPE` 选择存储方式：

```bash
# 使用 SQLite（推荐用于单机部署）
export DB_TYPE=sqlite
export SQLITE_PATH=./memory.db

# 使用 PostgreSQL（推荐用于生产环境）
export DB_TYPE=postgres
export DATABASE_URL=postgresql://user:password@localhost:5432/dbname

# 使用内存存储（默认，适用于开发测试）
# 无需配置，或不设置 DB_TYPE
```

## 内存存储（MemorySaver）

### 特点

- 数据存储在内存中，访问速度最快
- 进程退出后数据全部丢失
- 无需任何配置，开箱即用

### 适用场景

- 本地开发测试
- 临时演示
- 无状态服务的短期运行

### 配置

无需配置，默认使用内存存储。

## SQLite 存储（AsyncSqliteSaver）

### 特点

- 轻量级文件数据库
- 零配置，单文件存储
- 适合单机部署和小型应用

### 适用场景

- 单机部署的 Agent 服务
- 轻量级应用场景
- 不需要多机共享数据的场景

### 配置

```bash
# 设置数据库类型
export DB_TYPE=sqlite

# 设置 SQLite 数据库文件路径（可选，默认 ./memory.db）
export SQLITE_PATH=./memory.db
```

### 依赖

使用 SQLite 存储需要安装以下依赖（脚手架已自动包含）：

```toml
[project.dependencies]
"langgraph-checkpoint-sqlite>=2.0.0"
"aiosqlite>=0.20.0"
```

### 代码示例

```python
import asyncio
from src.storage.memory import aget_memory_saver

async def main():
    # 使用异步接口获取 SQLite 存储
    saver = await aget_memory_saver()

    # 使用 saver 进行 checkpoint 操作
    config = {"configurable": {"thread_id": "test_thread"}}
    checkpoint = await saver.aget(config)
    print(f"Checkpoint: {checkpoint}")

if __name__ == "__main__":
    asyncio.run(main())
```

## PostgreSQL 存储（AsyncPostgresSaver）

### 特点

- 企业级关系型数据库
- 支持高并发和大数据量
- 适合生产环境和分布式部署

### 适用场景

- 生产环境部署
- 高并发访问场景
- 需要数据备份和恢复的场景
- 多机共享数据的场景

### 配置

```bash
# 设置数据库类型
export DB_TYPE=postgres

# 设置 PostgreSQL 连接字符串
export DATABASE_URL=postgresql://user:password@localhost:5432/dbname
```

连接字符串格式：

```
postgresql://[user]:[password]@[host]:[port]/[database]
```

### 依赖

使用 PostgreSQL 存储需要安装以下依赖（脚手架已自动包含）：

```toml
[project.dependencies]
"psycopg>=3.2.0"
"psycopg-pool>=3.2.0"
"langgraph-checkpoint-postgres>=2.0.0"
```

### 数据库准备

在使用 PostgreSQL 存储前，需要：

1. 创建数据库：

```sql
CREATE DATABASE agent_db;
```

2. 授予用户权限：

```sql
GRANT ALL PRIVILEGES ON DATABASE agent_db TO your_user;
```

### 代码示例

```python
import asyncio
from src.storage.memory import aget_memory_saver

async def main():
    # 设置环境变量
    import os
    os.environ['DB_TYPE'] = 'postgres'
    os.environ['DATABASE_URL'] = 'postgresql://user:password@localhost:5432/agent_db'

    # 获取 PostgreSQL 存储
    saver = await aget_memory_saver()

    # 使用 saver 进行 checkpoint 操作
    config = {"configurable": {"thread_id": "test_thread"}}
    checkpoint = await saver.aget(config)
    print(f"Checkpoint: {checkpoint}")

if __name__ == "__main__":
    asyncio.run(main())
```

## 存储选择指南

### 决策流程图

```
是否需要数据持久化？
├── 否 → 内存存储（开发测试）
└── 是 → 单机部署还是集群？
    ├── 单机 → SQLite（轻量级、简单易用）
    └── 集群/生产 → PostgreSQL（企业级、高可靠）
```

### 各场景推荐

| 场景 | 推荐存储 | 理由 |
|-----|---------|------|
| 本地开发测试 | 内存存储 | 无需配置，快速启动 |
| 单机演示 | SQLite | 文件存储，部署简单 |
| 小型生产环境 | SQLite | 资源占用低，维护简单 |
| 中型生产环境 | PostgreSQL | 性能稳定，支持备份 |
| 大型分布式系统 | PostgreSQL | 高并发，支持集群 |

## 常见问题

### Q: 如何迁移数据从 SQLite 到 PostgreSQL？

A: 目前需要手动迁移。建议步骤：
1. 导出 SQLite 数据为 SQL 文件
2. 在 PostgreSQL 中创建相同结构的表
3. 导入数据到 PostgreSQL
4. 修改应用配置指向 PostgreSQL

### Q: SQLite 文件可以存储多大？

A: SQLite 官方限制为 281 TB，实际使用中建议控制在几十 GB 以内。如果数据量较大，建议使用 PostgreSQL。

### Q: 生产环境可以使用 SQLite 吗？

A: 可以，但有一定限制：
- 适合读多写少的场景
- 不适合高并发写入
- 需要做好文件备份
- 不能用于多机部署

对于要求更高的生产环境，建议使用 PostgreSQL。

### Q: 如何备份 SQLite 数据库？

A: SQLite 数据库是单个文件，直接复制文件即可备份：

```bash
# 备份
cp memory.db memory.db.backup.$(date +%Y%m%d)

# 恢复
cp memory.db.backup.20250101 memory.db
```

### Q: 连接 PostgreSQL 时报错 "connection refused" 怎么办？

A: 可能原因和解决方案：
1. PostgreSQL 服务未启动 - 检查服务状态并启动
2. 连接参数错误 - 检查 host、port、user、password
3. 防火墙阻挡 - 开放 5432 端口或关闭防火墙
4. PostgreSQL 未监听外部连接 - 修改 postgresql.conf 和 pg_hba.conf

## 相关文档

- [LangGraph Checkpoint 文档](https://langchain-ai.github.io/langgraph/concepts/persistence/)
- [SQLite 官方文档](https://www.sqlite.org/docs.html)
- [PostgreSQL 官方文档](https://www.postgresql.org/docs/)
- [LangGraph 检查点指南](https://langchain-ai.github.io/langgraph/how-tos/persistence/)

---

如有问题，请提交 Issue 或联系维护者。
