from typing import Optional, Union
import logging
import time
import os

from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.base import BaseCheckpointSaver

logger = logging.getLogger(__name__)

# 数据库连接超时时间（秒），每次尝试 15 秒，共尝试 2 次
DB_CONNECTION_TIMEOUT = 15
DB_MAX_RETRIES = 2

# 可选导入 Postgres 相关模块
psycopg = None
AsyncConnectionPool = None
PostgresSaver = None
AsyncPostgresSaver = None

try:
    import psycopg
    from psycopg_pool import AsyncConnectionPool
    from langgraph.checkpoint.postgres import PostgresSaver
    from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
except ImportError:
    logger.info("Postgres dependencies not available")

# 可选导入 SQLite 相关模块
AsyncSqliteSaver = None
aiosqlite = None

try:
    from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
    import aiosqlite
except ImportError:
    logger.info("SQLite dependencies not available")


class MemoryManager:
    """Memory Manager 单例类

    此类管理记忆存储的初始化和访问。支持 PostgreSQL、SQLite 和内存存储三种模式，
    通过 DB_TYPE 环境变量进行配置。

    架构:
    - DB_TYPE=postgres  → 使用 PostgreSQL (AsyncPostgresSaver)
    - DB_TYPE=sqlite    → 使用 SQLite (AsyncSqliteSaver)
    - DB_TYPE 未设置/无效 → 使用 MemorySaver (兜底)

    注意: SQLite 使用 AsyncSqliteSaver 时，我们需要异步初始化连接，
    但 MemoryManager 的 get_checkpointer() 是同步的。因此，
    我们使用异步的 aget_checkpointer() 方法来处理 SQLite 的初始化。
    """

    _instance: Optional['MemoryManager'] = None
    _checkpointer: Optional[Union['AsyncPostgresSaver', 'AsyncSqliteSaver', MemorySaver]] = None
    _pool: Optional['AsyncConnectionPool'] = None
    _sqlite_conn: Optional['aiosqlite.Connection'] = None
    _setup_done: bool = False
    _db_type: Optional[str] = None
    _init_error: Optional[Exception] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _get_db_type(self) -> Optional[str]:
        """从环境变量读取数据库类型配置"""
        if self._db_type is not None:
            return self._db_type
        db_type = os.environ.get('DB_TYPE', '').lower().strip()
        if db_type in ('postgres', 'postgresql', 'sqlite'):
            self._db_type = db_type
            return db_type
        return None

    def _get_sqlite_path(self) -> str:
        """获取 SQLite 数据库文件路径"""
        path = os.environ.get('SQLITE_PATH', '').strip()
        if path:
            return path
        return './memory.db'

    def _connect_with_retry(self, db_url: str) -> Optional['psycopg.Connection']:
        """带重试的数据库连接，每次 15 秒超时，共尝试 2 次"""
        if psycopg is None:
            return None

        last_error = None
        for attempt in range(1, DB_MAX_RETRIES + 1):
            try:
                logger.info(f"Attempting database connection (attempt {attempt}/{DB_MAX_RETRIES})")
                conn = psycopg.connect(db_url, autocommit=True, connect_timeout=DB_CONNECTION_TIMEOUT)
                logger.info(f"Database connection established on attempt {attempt}")
                return conn
            except Exception as e:
                last_error = e
                logger.warning(f"Database connection attempt {attempt} failed: {e}")
                if attempt < DB_MAX_RETRIES:
                    time.sleep(1)  # 重试前短暂等待
        logger.error(f"All {DB_MAX_RETRIES} database connection attempts failed, last error: {last_error}")
        return None

    def _setup_postgres_tables(self, db_url: str) -> bool:
        """同步创建 PostgreSQL schema 和表（只执行一次），返回是否成功"""
        if self._setup_done:
            return True

        if PostgresSaver is None:
            return False

        conn = self._connect_with_retry(db_url)
        if conn is None:
            return False

        try:
            with conn.cursor() as cur:
                cur.execute("CREATE SCHEMA IF NOT EXISTS memory")
            conn.execute("SET search_path TO memory")
            PostgresSaver(conn).setup()
            self._setup_done = True
            logger.info("PostgreSQL memory schema and tables created")
            return True
        except Exception as e:
            logger.warning(f"Failed to setup PostgreSQL schema/tables: {e}")
            return False
        finally:
            conn.close()

    def _get_db_url_safe(self) -> Optional[str]:
        """安全获取 PostgreSQL db_url，失败时返回 None"""
        if psycopg is None:
            logger.warning("Postgres dependencies not available, will fallback to MemorySaver")
            return None
        try:
            from src.storage.database.db import get_db_url
            db_url = get_db_url()
            if db_url and db_url.strip():
                return db_url
            logger.warning("db_url is empty, will fallback to MemorySaver")
            return None
        except Exception as e:
            logger.warning(f"Failed to get db_url: {e}, will fallback to MemorySaver")
            return None

    def _create_fallback_checkpointer(self) -> MemorySaver:
        """创建内存兜底 checkpointer"""
        self._checkpointer = MemorySaver()
        logger.warning("Using MemorySaver as fallback checkpointer (data will not persist across restarts)")
        return self._checkpointer

    def _create_postgres_checkpointer(self) -> Optional[BaseCheckpointSaver]:
        """创建 PostgreSQL checkpointer，失败返回 None"""
        if AsyncConnectionPool is None or AsyncPostgresSaver is None:
            return None

        # 获取 db_url
        db_url = self._get_db_url_safe()
        if not db_url:
            return None

        # 创建 schema 和表
        if not self._setup_postgres_tables(db_url):
            return None

        # 连接字符串加上 search_path
        if "?" in db_url:
            db_url = f"{db_url}&options=-csearch_path%3Dmemory"
        else:
            db_url = f"{db_url}?options=-csearch_path%3Dmemory"

        try:
            self._pool = AsyncConnectionPool(
                conninfo=db_url,
                timeout=DB_CONNECTION_TIMEOUT,
                min_size=1,
                max_idle=300,
            )
            self._checkpointer = AsyncPostgresSaver(self._pool)
            logger.info("AsyncPostgresSaver initialized successfully")
            return self._checkpointer
        except Exception as e:
            logger.warning(f"Failed to create AsyncPostgresSaver: {e}")
            return None

    async def _create_sqlite_checkpointer(self) -> Optional[BaseCheckpointSaver]:
        """异步创建 SQLite checkpointer，失败返回 None"""
        if AsyncSqliteSaver is None or aiosqlite is None:
            logger.warning("SQLite dependencies not available")
            return None

        sqlite_path = self._get_sqlite_path()
        logger.info(f"Using SQLite database at: {sqlite_path}")

        try:
            # 手动创建 aiosqlite 连接，这样我们可以控制连接的生命周期
            self._sqlite_conn = await aiosqlite.connect(sqlite_path)
            # 创建 AsyncSqliteSaver，传入我们管理的连接
            self._checkpointer = AsyncSqliteSaver(self._sqlite_conn)
            self._setup_done = True
            logger.info("AsyncSqliteSaver initialized successfully")
            return self._checkpointer
        except Exception as e:
            logger.warning(f"Failed to create AsyncSqliteSaver: {e}")
            # 清理连接
            if self._sqlite_conn is not None:
                try:
                    await self._sqlite_conn.close()
                except:
                    pass
                self._sqlite_conn = None
            return None

    def get_checkpointer(self) -> BaseCheckpointSaver:
        """获取 checkpointer (同步版本)

        注意: 对于 SQLite，此方法在第一次调用时会返回 MemorySaver 作为占位符，
        并在后台记录需要异步初始化。实际的 SQLite 初始化需要调用 aget_checkpointer()。

        根据 DB_TYPE 环境变量选择数据库:
        - DB_TYPE=postgres → 使用 PostgreSQL
        - DB_TYPE=sqlite → 使用 SQLite (或通过异步接口)
        - DB_TYPE 未设置/无效 → 使用 MemorySaver (兜底)

        任何数据库连接失败都会退化为 MemorySaver
        """
        if self._checkpointer is not None:
            return self._checkpointer

        db_type = self._get_db_type()

        # DB_TYPE=postgres → 尝试 PostgreSQL
        if db_type in ('postgres', 'postgresql'):
            logger.info("DB_TYPE=postgres, attempting to use PostgreSQL")
            checkpointer = self._create_postgres_checkpointer()
            if checkpointer is not None:
                return checkpointer
            logger.warning("PostgreSQL connection failed, falling back to MemorySaver")
            return self._create_fallback_checkpointer()

        # DB_TYPE=sqlite → SQLite 需要异步初始化
        # 在同步方法中，我们返回 MemorySaver 并记录警告
        if db_type == 'sqlite':
            logger.info("DB_TYPE=sqlite, SQLite requires async initialization")
            logger.info("Please use aget_checkpointer() for SQLite, or MemorySaver will be used as placeholder")
            # 返回 MemorySaver 作为占位符
            return self._create_fallback_checkpointer()

        # DB_TYPE 未设置或无效 → 使用 MemorySaver
        logger.info("DB_TYPE not set or invalid, using MemorySaver as fallback")
        return self._create_fallback_checkpointer()

    async def aget_checkpointer(self) -> BaseCheckpointSaver:
        """异步获取 checkpointer

        此方法应该被异步代码调用以正确初始化 SQLite 或 PostgreSQL。
        """
        if self._checkpointer is not None:
            # 检查是否是 MemorySaver（可能是之前的占位符）
            if isinstance(self._checkpointer, MemorySaver):
                # 如果是 SQLite 模式，尝试异步初始化真正的存储
                db_type = self._get_db_type()
                if db_type == 'sqlite':
                    self._checkpointer = None  # 清除占位符
                    return await self.aget_checkpointer()
            return self._checkpointer

        db_type = self._get_db_type()

        # DB_TYPE=postgres → 尝试 PostgreSQL
        if db_type in ('postgres', 'postgresql'):
            logger.info("DB_TYPE=postgres, attempting to use PostgreSQL")
            checkpointer = self._create_postgres_checkpointer()
            if checkpointer is not None:
                return checkpointer
            logger.warning("PostgreSQL connection failed, falling back to MemorySaver")
            return self._create_fallback_checkpointer()

        # DB_TYPE=sqlite → 异步初始化 SQLite
        if db_type == 'sqlite':
            logger.info("DB_TYPE=sqlite, attempting to use SQLite (async)")
            checkpointer = await self._create_sqlite_checkpointer()
            if checkpointer is not None:
                return checkpointer
            logger.warning("SQLite connection failed, falling back to MemorySaver")
            return self._create_fallback_checkpointer()

        # DB_TYPE 未设置或无效 → 使用 MemorySaver
        logger.info("DB_TYPE not set or invalid, using MemorySaver as fallback")
        return self._create_fallback_checkpointer()


_memory_manager: Optional[MemoryManager] = None


def get_memory_saver() -> BaseCheckpointSaver:
    """获取 checkpointer，根据 DB_TYPE 环境变量选择数据库，失败时退化为 MemorySaver

    注意: 此方法返回的是同步的 checkpointer。对于 SQLite 存储，需要在异步上下文中
    使用 aget_memory_saver() 来正确初始化。
    """
    global _memory_manager
    if _memory_manager is None:
        _memory_manager = MemoryManager()
    return _memory_manager.get_checkpointer()


async def aget_memory_saver() -> BaseCheckpointSaver:
    """异步获取 checkpointer

    此方法应该被异步代码调用以正确初始化 SQLite 或 PostgreSQL。
    """
    global _memory_manager
    if _memory_manager is None:
        _memory_manager = MemoryManager()
    return await _memory_manager.aget_checkpointer()
