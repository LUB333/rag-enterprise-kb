/**
 * API 服务
 * 封装后端接口调用
 */

const API_BASE = "http://localhost:8000/api/v1";

/**
 * 获取系统状态
 */
export async function getSystemStatus() {
  const res = await fetch(`${API_BASE}/system/status`);
  return res.json();
}

/**
 * 创建知识库
 */
export async function createKnowledgeBase(name, description = "") {
  const res = await fetch(`${API_BASE}/kb/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, description }),
  });
  return res.json();
}

/**
 * 获取知识库列表
 */
export async function listKnowledgeBases() {
  const res = await fetch(`${API_BASE}/kb/`);
  return res.json();
}

/**
 * 上传文档
 */
export async function uploadDocument(kbId, file) {
  const formData = new FormData();
  formData.append("file", file);

  const res = await fetch(`${API_BASE}/kb/${kbId}/upload`, {
    method: "POST",
    body: formData,
  });
  return res.json();
}

/**
 * 获取文档列表
 */
export async function listDocuments(kbId) {
  const res = await fetch(`${API_BASE}/kb/${kbId}/documents`);
  return res.json();
}

/**
 * 删除文档
 */
export async function deleteDocument(kbId, docId) {
  const res = await fetch(`${API_BASE}/kb/${kbId}/documents/${docId}`, {
    method: "DELETE",
  });
  return res.json();
}

/**
 * 发送聊天请求
 */
export async function chat(question, kbId, intent = "qa", history = [], useRag = true) {
  const res = await fetch(`${API_BASE}/chat/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, kb_id: kbId, intent, history, use_rag: useRag }),
  });
  return res.json();
}

/**
 * 流式聊天（SSE）
 */
export function chatStream(question, kbId, intent = "qa", history = [], onMessage) {
  const eventSource = new EventSource(
    `${API_BASE}/chat/stream?question=${encodeURIComponent(question)}&kb_id=${kbId}&intent=${intent}`
  );

  eventSource.onmessage = (event) => {
    const data = JSON.parse(event.data);
    onMessage(data);

    if (data.type === "done" || data.type === "error") {
      eventSource.close();
    }
  };

  eventSource.onerror = (error) => {
    console.error("SSE error:", error);
    eventSource.close();
  };

  return eventSource;
}

// ==================== 对话管理 ====================

/**
 * 获取对话列表
 */
export async function listConversations() {
  const res = await fetch(`${API_BASE}/conversations/`);
  return res.json();
}

/**
 * 创建新对话
 */
export async function createConversation(kbId = "", kbName = "") {
  const params = new URLSearchParams();
  if (kbId) params.append("kb_id", kbId);
  if (kbName) params.append("kb_name", kbName);

  const res = await fetch(`${API_BASE}/conversations/?${params}`, {
    method: "POST",
  });
  return res.json();
}

/**
 * 获取对话详情
 */
export async function getConversation(convId) {
  const res = await fetch(`${API_BASE}/conversations/${convId}`);
  return res.json();
}

/**
 * 添加消息到对话
 */
export async function addMessage(convId, role, content, metadata = null) {
  const params = new URLSearchParams({
    role,
    content,
  });
  if (metadata) {
    params.append("metadata", JSON.stringify(metadata));
  }

  const res = await fetch(`${API_BASE}/conversations/${convId}/messages?${params}`, {
    method: "POST",
  });
  return res.json();
}

/**
 * 删除对话
 */
export async function deleteConversation(convId) {
  const res = await fetch(`${API_BASE}/conversations/${convId}`, {
    method: "DELETE",
  });
  return res.json();
}

/**
 * 更新对话标题
 */
export async function updateConversationTitle(convId, title) {
  const params = new URLSearchParams({ title });

  const res = await fetch(`${API_BASE}/conversations/${convId}/title?${params}`, {
    method: "PUT",
  });
  return res.json();
}
