"""
问答相关接口
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from app.models.schemas import ChatRequest, ChatResponse, BaseResponse
from app.services.rag_service import rag_service
from app.services.llm_service import llm_service
import json

router = APIRouter(prefix="/chat", tags=["问答"])


@router.post("/", response_model=BaseResponse)
async def chat(request: ChatRequest):
    """
    发送聊天请求
    
    智能模式：优先检索知识库，无结果时使用通用知识
    
    根据意图类型返回不同格式的回答：
    - qa: 普通问答
    - swot: SWOT 分析
    - summary: 总结
    - compare: 对比
    """
    try:
        # 检查是否指定了知识库
        if not request.kb_id:
            return BaseResponse(
                code=400,
                message="请先选择知识库",
                data=None
            )
        
        # 检索相关文档（优先知识库）
        results = rag_service.retrieve(
            query=request.question,
            kb_id=request.kb_id,
            top_k=5
        )
        
        # 构建上下文
        context = rag_service.build_context(results)
        
        # 构建提示词（自动处理有无上下文的情况）
        prompt = llm_service.build_prompt(
            question=request.question,
            context=context,
            intent=request.intent
        )
        
        # 调用 LLM 生成回答
        answer = await llm_service.generate(
            prompt=prompt,
            history=request.history
        )
        
        return BaseResponse(
            code=200,
            message="问答完成",
            data={
                "question": request.question,
                "intent": request.intent,
                "answer": answer,
                "retrieved_documents": len(results),
                "context": context
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"问答处理失败: {str(e)}")


@router.post("/stream")
async def chat_stream(request: ChatRequest):
    """
    流式聊天（SSE）
    
    使用 Server-Sent Events 返回流式响应
    智能模式：优先检索知识库，无结果时使用通用知识
    """
    async def event_generator():
        try:
            # 检查是否指定了知识库
            if not request.kb_id:
                yield f"data: {json.dumps({'error': '请先选择知识库'}, ensure_ascii=False)}\n\n"
                return
            
            # 检索相关文档
            results = rag_service.retrieve(
                query=request.question,
                kb_id=request.kb_id,
                top_k=5
            )
            
            # 构建上下文
            context = rag_service.build_context(results)
            
            # 构建提示词
            prompt = llm_service.build_prompt(
                question=request.question,
                context=context,
                intent=request.intent
            )
            
            # 发送检索信息
            yield f"data: {json.dumps({'type': 'retrieval', 'count': len(results)}, ensure_ascii=False)}\n\n"
            
            # 流式生成回答
            full_answer = ""
            async for chunk in llm_service.generate_stream(
                prompt=prompt,
                history=request.history
            ):
                full_answer += chunk
                yield f"data: {json.dumps({'type': 'chunk', 'content': chunk}, ensure_ascii=False)}\n\n"
            
            # 发送完成信号
            yield f"data: {json.dumps({'type': 'done', 'answer': full_answer}, ensure_ascii=False)}\n\n"
        
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)}, ensure_ascii=False)}\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )
