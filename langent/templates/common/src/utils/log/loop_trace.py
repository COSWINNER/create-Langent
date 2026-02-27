"""
Loop tracing module.
Provides configuration for LangGraph execution with callbacks.
"""

import os
from langchain_core.runnables import RunnableConfig
from src.utils.log.common import get_execute_mode
from src.utils.log.node_log import Logger

# Configuration
space_id = os.getenv("SPACE_ID", "")
commit_hash = os.getenv("COMMIT_HASH", "")


def init_config(graph, ctx):
    """
    Initialize run configuration for agent graphs.

    Args:
        graph: The LangGraph instance
        ctx: Execution context

    Returns:
        RunnableConfig with callbacks
    """
    config = RunnableConfig(
        callbacks=[],
    )
    return config


#保留add_trace_tags函数，作为对trace.set_tags的简单包装
def add_trace_tags(trace, tags):
    """
    为trace添加标签
    :param trace: trace对象
    :param tags: 标签字典
    """
    # 使用set_tags方法
    trace.set_tags(tags)


__all__ = [
    "init_config",
    "add_trace_tags",
]
