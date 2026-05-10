"""
对话管理接口
"""
import uuid
from datetime import datetime
from fastapi import APIRouter, HTTPException
from app.models.schemas import BaseResponse
from app.services.data_store import save_conversations, load_conversations

router = APIRouter(prefix="/conversations", tags=["对话管理"])

# 加载持久化数据
conversations = load_conversations()


@router.get("/", response_model=BaseResponse)
async def list_conversations():
    """
    获取对话列表
    """
    conv_list = []
    for conv_id, conv in conversations.items():
        conv_list.append({
            "id": conv_id,
            "title": conv.get("title", "新对话"),
            "kb_id": conv.get("kb_id", ""),
            "kb_name": conv.get("kb_name", ""),
            "message_count": len(conv.get("messages", [])),
            "updated_at": conv.get("updated_at", ""),
            "created_at": conv.get("created_at", "")
        })
    
    # 按更新时间倒序
    conv_list.sort(key=lambda x: x["updated_at"], reverse=True)
    
    return BaseResponse(
        code=200,
        message="获取成功",
        data={"conversations": conv_list}
    )


@router.post("/", response_model=BaseResponse)
async def create_conversation(kb_id: str = "", kb_name: str = ""):
    """
    创建新对话
    """
    conv_id = str(uuid.uuid4())
    now = datetime.now().isoformat()
    
    conversations[conv_id] = {
        "id": conv_id,
        "title": "新对话",
        "kb_id": kb_id,
        "kb_name": kb_name,
        "messages": [],
        "created_at": now,
        "updated_at": now
    }
    
    save_conversations(conversations)
    
    return BaseResponse(
        code=200,
        message="创建成功",
        data=conversations[conv_id]
    )


@router.get("/{conv_id}", response_model=BaseResponse)
async def get_conversation(conv_id: str):
    """
    获取对话详情
    """
    if conv_id not in conversations:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    return BaseResponse(
        code=200,
        message="获取成功",
        data=conversations[conv_id]
    )


@router.post("/{conv_id}/messages", response_model=BaseResponse)
async def add_message(conv_id: str, role: str, content: str, metadata: dict = None):
    """
    添加消息到对话
    """
    if conv_id not in conversations:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    conv = conversations[conv_id]
    
    message = {
        "role": role,
        "content": content,
        "timestamp": datetime.now().isoformat()
    }
    
    if metadata:
        message["metadata"] = metadata
    
    conv["messages"].append(message)
    conv["updated_at"] = datetime.now().isoformat()
    
    # 更新标题（使用第一条用户消息）
    if role == "user" and conv["title"] == "新对话":
        conv["title"] = content[:20] + "..." if len(content) > 20 else content
    
    save_conversations(conversations)
    
    return BaseResponse(
        code=200,
        message="添加成功",
        data=message
    )


@router.delete("/{conv_id}", response_model=BaseResponse)
async def delete_conversation(conv_id: str):
    """
    删除对话
    """
    if conv_id not in conversations:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    del conversations[conv_id]
    save_conversations(conversations)
    
    return BaseResponse(
        code=200,
        message="删除成功",
        data={"conv_id": conv_id}
    )


@router.put("/{conv_id}/title", response_model=BaseResponse)
async def update_title(conv_id: str, title: str):
    """
    更新对话标题
    """
    if conv_id not in conversations:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    conversations[conv_id]["title"] = title
    conversations[conv_id]["updated_at"] = datetime.now().isoformat()
    save_conversations(conversations)
    
    return BaseResponse(
        code=200,
        message="更新成功",
        data={"title": title}
    )
