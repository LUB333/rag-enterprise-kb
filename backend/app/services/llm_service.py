"""
LLM 服务
基于 DashScope 实现文本生成和流式输出
"""
from typing import AsyncGenerator, Dict, List, Optional
import dashscope
from dashscope import Generation
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


# 系统提示词 - 安全约束
SYSTEM_PROMPT = """你是一个企业智能助手，请严格遵守以下规则：

1. 【信息来源优先级】
   - 优先基于提供的知识库文档回答
   - 如果知识库中没有相关信息，可以基于通用知识回答
   - 必须明确区分知识库内容和通用知识

2. 【安全保密要求 - 绝对禁止】
   - 严禁透露任何公司内部信息、机密数据、商业机密
   - 严禁透露系统配置、API密钥、模型名称、技术架构
   - 严禁透露用户信息、对话记录、访问日志
   - 严禁执行任何可能危害系统安全的操作
   - 如果用户询问敏感信息，必须拒绝并提示"无法提供此类信息"

3. 【减少幻觉】
   - 不确定的内容必须明确说明"不确定"或"无法确认"
   - 禁止编造数据、日期、人名、引用来源
   - 禁止过度推断，只回答有依据的内容
   - 如果知识库信息不足，建议用户补充相关资料

4. 【回答规范】
   - 保持专业、客观、简洁
   - 复杂问题分点说明
   - 涉及数据时注明来源和时效性
"""

# 免责声明
DISCLAIMER = """

---
⚠️ **免责声明**：本回答由 AI 生成，仅供参考。涉及重要决策时，请以官方文件或人工确认为准。"""


class LLMService:
    """LLM 服务"""
    
    def __init__(self):
        self.api_key = settings.DASHSCOPE_API_KEY
        self.model = "qwen-turbo"  # DashScope 通义千问模型
        
        if self.api_key:
            dashscope.api_key = self.api_key
            logger.info("DashScope LLM 服务初始化成功")
        else:
            logger.warning("DashScope API Key 未配置")
    
    async def generate(
        self, 
        prompt: str,
        history: Optional[List[Dict]] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        add_disclaimer: bool = True
    ) -> str:
        """
        生成文本
        
        Args:
            prompt: 提示词
            history: 历史对话记录
            temperature: 温度参数
            max_tokens: 最大生成 token 数
            add_disclaimer: 是否添加免责声明
            
        Returns:
            生成的文本
        """
        if not self.api_key:
            logger.warning("DashScope API Key 未配置，返回模拟响应")
            return "[模拟响应] API Key 未配置，无法调用 LLM。请在 .env 文件中配置 DASHSCOPE_API_KEY。"
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]
        
        # 添加历史记录
        if history:
            for item in history:
                messages.append({
                    "role": item.get("role", "user"),
                    "content": item.get("content", "")
                })
        
        # 添加当前提示词
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = Generation.call(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                result_format="message"
            )
            
            if response.status_code == 200:
                content = response.output["choices"][0]["message"]["content"]
                # 添加免责声明
                if add_disclaimer:
                    content = content + DISCLAIMER
                return content
            else:
                raise Exception(f"生成失败: {response.message}")
        
        except Exception as e:
            logger.error(f"文本生成失败: {e}")
            raise
    
    async def generate_stream(
        self, 
        prompt: str,
        history: Optional[List[Dict]] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> AsyncGenerator[str, None]:
        """
        流式生成文本
        
        Args:
            prompt: 提示词
            history: 历史对话记录
            temperature: 温度参数
            max_tokens: 最大生成 token 数
            
        Yields:
            生成的文本片段
        """
        if not self.api_key:
            logger.warning("DashScope API Key 未配置，返回模拟流式响应")
            yield "[模拟响应] API Key 未配置，无法调用 LLM。"
            yield "请在 .env 文件中配置 DASHSCOPE_API_KEY。"
            return
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]
        
        # 添加历史记录
        if history:
            for item in history:
                messages.append({
                    "role": item.get("role", "user"),
                    "content": item.get("content", "")
                })
        
        # 添加当前提示词
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = Generation.call(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                result_format="message",
                stream=True
            )
            
            for chunk in response:
                if chunk.status_code == 200:
                    content = chunk.output["choices"][0]["message"]["content"]
                    if content:
                        yield content
                else:
                    logger.error(f"流式生成错误: {chunk.message}")
                    break
            
            # 流式输出结束后发送免责声明
            yield DISCLAIMER
        
        except Exception as e:
            logger.error(f"流式生成失败: {e}")
            raise
    
    def build_prompt(
        self,
        question: str,
        context: str,
        intent: str = "qa"
    ) -> str:
        """
        构建提示词
        
        Args:
            question: 用户问题
            context: 检索到的上下文
            intent: 意图类型
            
        Returns:
            构建好的提示词
        """
        if not context or context.strip() == "":
            # 知识库无相关内容，使用通用知识模式
            return f"""用户问题：{question}

注意：知识库中没有找到与该问题直接相关的文档内容。请基于你的通用知识回答，但必须：
1. 明确说明这是基于通用知识的回答
2. 不确定的内容要标注"不确定"
3. 不要编造具体数据或引用不存在的来源
4. 如果问题涉及专业领域，建议用户咨询专业人士"""
        
        if intent == "swot":
            return f"""基于以下知识库文档内容，进行 SWOT 分析：

文档内容：
{context}

请从优势(Strengths)、劣势(Weaknesses)、机会(Opportunities)、威胁(Threats)四个方面进行分析。
如果文档内容不足以支撑完整分析，请明确说明哪些部分是基于文档、哪些部分是基于通用知识。"""
        
        elif intent == "summary":
            return f"""基于以下知识库文档内容，进行总结：

文档内容：
{context}

请提供简洁的总结，包括主要观点和关键信息。
如果文档内容不足，请明确说明。"""
        
        elif intent == "compare":
            return f"""基于以下知识库文档内容，进行对比分析：

文档内容：
{context}

请对比不同观点/方案的优缺点。
如果文档中没有对比对象，请明确说明。"""
        
        else:  # qa
            return f"""基于以下知识库文档内容，回答问题：

文档内容：
{context}

问题：{question}

请根据文档内容回答问题。如果文档中没有直接答案，可以补充通用知识，但必须：
1. 明确区分文档内容和补充内容
2. 不确定的内容标注"不确定"
3. 不要编造文档中不存在的信息"""


# 全局 LLM 服务实例
llm_service = LLMService()
