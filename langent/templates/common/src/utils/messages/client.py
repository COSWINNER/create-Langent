from dataclasses import dataclass, field
from typing import List, Optional, Literal, Dict, Any

MESSAGE_TYPE_QUERY = "query"
MessageType = Literal["query"]

# 消息块类型
BLOCK_TYPE_TEXT = "text"
BLOCK_TYPE_IMAGE = "image"
BLOCK_TYPE_FILE = "file"
BLOCK_TYPE_AUDIO = "audio"
BLOCK_TYPE_VIDEO = "video"

BlockType = Literal["text", "image", "file", "audio", "video"]


@dataclass
class PromptBlockContent:
    text: Optional[str] = field(default=None)
    # LangChain 标准多模态数据
    image_data: Optional[Dict[str, Any]] = field(default=None)
    file_data: Optional[Dict[str, Any]] = field(default=None)
    audio_data: Optional[Dict[str, Any]] = field(default=None)
    video_data: Optional[Dict[str, Any]] = field(default=None)


@dataclass
class PromptBlock:
    type: BlockType = field(default_factory=str)
    content: PromptBlockContent = field(default_factory=PromptBlockContent)


@dataclass
class QueryDetail:
    prompt: List[PromptBlock] = field(default_factory=list)


@dataclass
class ClientMessageContent:
    query: Optional[QueryDetail] = field(default=None)


@dataclass
class ClientMessage:
    type: MessageType = field(default_factory=str)
    project_id: str = field(default_factory=str)
    session_id: str = field(default_factory=str)
    local_msg_id: str = field(default_factory=str)
    content: ClientMessageContent = field(default_factory=ClientMessageContent)
