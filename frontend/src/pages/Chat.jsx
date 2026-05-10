/**
 * 问答页面（支持多对话）
 */
import { useState, useRef, useEffect } from "react";
import {
  Card,
  Input,
  Button,
  Select,
  Radio,
  message,
  Spin,
  Tag,
  List,
  Popconfirm,
  Divider,
} from "antd";
import {
  SendOutlined,
  RobotOutlined,
  UserOutlined,
  PlusOutlined,
  DeleteOutlined,
  MessageOutlined,
} from "@ant-design/icons";
import {
  chat,
  listKnowledgeBases,
  listConversations,
  createConversation,
  getConversation,
  addMessage,
  deleteConversation,
  updateConversationTitle,
} from "../services/api";

const { TextArea } = Input;

export default function Chat() {
  const [kbs, setKbs] = useState([]);
  const [selectedKb, setSelectedKb] = useState(null);
  const [intent, setIntent] = useState("qa");
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);

  // 对话管理
  const [conversations, setConversations] = useState([]);
  const [currentConvId, setCurrentConvId] = useState(null);
  const [currentMessages, setCurrentMessages] = useState([]);
  const [editingTitle, setEditingTitle] = useState(null);
  const [editTitleValue, setEditTitleValue] = useState("");

  const messagesEndRef = useRef(null);

  useEffect(() => {
    fetchKbs();
    fetchConversations();
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [currentMessages]);

  async function fetchKbs() {
    try {
      const res = await listKnowledgeBases();
      if (res.code === 200) {
        const kbList = res.data.knowledge_bases || [];
        setKbs(kbList);
        if (kbList.length > 0 && !selectedKb) {
          setSelectedKb(kbList[0].id);
        }
      }
    } catch (e) {
      message.error("获取知识库失败");
    }
  }

  async function fetchConversations() {
    try {
      const res = await listConversations();
      if (res.code === 200) {
        setConversations(res.data.conversations || []);
      }
    } catch (e) {
      console.error("获取对话列表失败", e);
    }
  }

  async function handleNewConversation() {
    if (!selectedKb) {
      message.warning("请先选择知识库");
      return;
    }

    const kb = kbs.find((k) => k.id === selectedKb);
    try {
      const res = await createConversation(selectedKb, kb?.name || "");
      if (res.code === 200) {
        message.success("创建新对话");
        await fetchConversations();
        setCurrentConvId(res.data.id);
        setCurrentMessages([]);
      }
    } catch (e) {
      message.error("创建对话失败");
    }
  }

  async function handleSelectConversation(convId) {
    try {
      const res = await getConversation(convId);
      if (res.code === 200) {
        setCurrentConvId(convId);
        setCurrentMessages(res.data.messages || []);
        if (res.data.kb_id) {
          setSelectedKb(res.data.kb_id);
        }
      }
    } catch (e) {
      message.error("获取对话失败");
    }
  }

  async function handleDeleteConversation(convId) {
    try {
      const res = await deleteConversation(convId);
      if (res.code === 200) {
        message.success("删除成功");
        await fetchConversations();
        if (currentConvId === convId) {
          setCurrentConvId(null);
          setCurrentMessages([]);
        }
      }
    } catch (e) {
      message.error("删除失败");
    }
  }

  function scrollToBottom() {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }

  function handleStartEditTitle(conv) {
    setEditingTitle(conv.id);
    setEditTitleValue(conv.title);
  }

  async function handleSaveTitle(convId) {
    if (!editTitleValue.trim()) {
      message.warning("标题不能为空");
      return;
    }
    try {
      const res = await updateConversationTitle(convId, editTitleValue.trim());
      if (res.code === 200) {
        message.success("标题已更新");
        setEditingTitle(null);
        await fetchConversations();
      }
    } catch (e) {
      message.error("更新标题失败");
    }
  }

  function handleCancelEditTitle() {
    setEditingTitle(null);
    setEditTitleValue("");
  }

  async function handleSend() {
    if (!question.trim()) {
      message.warning("请输入问题");
      return;
    }

    if (!selectedKb) {
      message.warning("请先选择知识库");
      return;
    }

    // 如果没有当前对话，自动创建
    let convId = currentConvId;
    if (!convId) {
      const kb = kbs.find((k) => k.id === selectedKb);
      try {
        const res = await createConversation(selectedKb, kb?.name || "");
        if (res.code === 200) {
          convId = res.data.id;
          setCurrentConvId(convId);
          await fetchConversations();
        }
      } catch (e) {
        message.error("创建对话失败");
        return;
      }
    }

    const userMessage = { role: "user", content: question };
    setCurrentMessages((prev) => [...prev, userMessage]);

    // 保存用户消息到后端
    await addMessage(convId, "user", question);

    setLoading(true);
    setQuestion("");

    try {
      const res = await chat(question, selectedKb, intent, []);
      if (res.code === 200) {
        const assistantMessage = {
          role: "assistant",
          content: res.data.answer,
          metadata: {
            intent: res.data.intent,
            retrievedDocuments: res.data.retrieved_documents,
          },
        };
        setCurrentMessages((prev) => [...prev, assistantMessage]);

        // 保存 AI 回复到后端
        await addMessage(convId, "assistant", res.data.answer, {
          intent: res.data.intent,
          retrievedDocuments: res.data.retrieved_documents,
        });

        // 刷新对话列表（更新标题）
        await fetchConversations();
      } else {
        message.error(res.message);
      }
    } catch (e) {
      message.error("请求失败");
    } finally {
      setLoading(false);
    }
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && e.ctrlKey) {
      handleSend();
    }
  }

  const intentOptions = [
    { label: "问答", value: "qa" },
    { label: "SWOT", value: "swot" },
    { label: "总结", value: "summary" },
    { label: "对比", value: "compare" },
  ];

  return (
    <div className="flex h-[calc(100vh-64px)]">
      {/* 左侧对话列表 */}
      <div className="w-64 border-r bg-gray-50 flex flex-col">
        <div className="p-4 border-b">
          <Button
            type="primary"
            icon={<PlusOutlined />}
            block
            onClick={handleNewConversation}
          >
            新建对话
          </Button>
        </div>

        <div className="flex-1 overflow-y-auto p-2">
          <List
            dataSource={conversations}
            renderItem={(conv) => (
              <List.Item
                className={`cursor-pointer rounded-lg mb-1 hover:bg-gray-200 ${currentConvId === conv.id ? "bg-blue-100" : ""
                  }`}
                onClick={() => handleSelectConversation(conv.id)}
                actions={[
                  <Popconfirm
                    title="确认删除？"
                    onConfirm={() => handleDeleteConversation(conv.id)}
                  >
                    <Button
                      icon={<DeleteOutlined />}
                      danger
                      size="small"
                      type="text"
                    />
                  </Popconfirm>,
                ]}
              >
                <List.Item.Meta
                  avatar={<MessageOutlined />}
                  title={
                    editingTitle === conv.id ? (
                      <div className="flex items-center gap-1" onClick={(e) => e.stopPropagation()}>
                        <Input
                          size="small"
                          value={editTitleValue}
                          onChange={(e) => setEditTitleValue(e.target.value)}
                          onPressEnter={() => handleSaveTitle(conv.id)}
                          autoFocus
                          className="text-sm"
                        />
                        <Button
                          size="small"
                          type="text"
                          onClick={() => handleSaveTitle(conv.id)}
                        >
                          ✓
                        </Button>
                        <Button
                          size="small"
                          type="text"
                          onClick={handleCancelEditTitle}
                        >
                          ✕
                        </Button>
                      </div>
                    ) : (
                      <span
                        className="text-sm font-medium truncate"
                        onDoubleClick={() => handleStartEditTitle(conv)}
                        title="双击修改标题"
                      >
                        {conv.title}
                      </span>
                    )
                  }
                  description={
                    <span className="text-xs text-gray-500">
                      {conv.message_count} 条消息
                    </span>
                  }
                />
              </List.Item>
            )}
          />
        </div>
      </div>

      {/* 右侧聊天区域 */}
      <div className="flex-1 flex flex-col p-6">
        <div className="flex justify-between items-center mb-4">
          <h1 className="text-2xl font-bold">智能问答</h1>
          <div className="flex items-center gap-4">
            <Select
              placeholder="选择知识库"
              value={selectedKb}
              onChange={setSelectedKb}
              style={{ width: 200 }}
              options={kbs.map((kb) => ({
                label: kb.name,
                value: kb.id,
              }))}
            />
            <Radio.Group
              value={intent}
              onChange={(e) => setIntent(e.target.value)}
              optionType="button"
              options={intentOptions}
            />
          </div>
        </div>

        {/* 消息列表 */}
        <Card className="flex-1 overflow-y-auto mb-4">
          {currentMessages.length === 0 ? (
            <div className="text-center text-gray-400 py-12">
              <RobotOutlined style={{ fontSize: 48 }} />
              <p className="mt-4">开始提问吧！</p>
              <p className="text-sm">
                选择知识库和意图类型，输入问题获取答案
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              {currentMessages.map((msg, index) => (
                <div
                  key={index}
                  className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"
                    }`}
                >
                  <div
                    className={`max-w-[70%] p-3 rounded-lg ${msg.role === "user"
                      ? "bg-blue-500 text-white"
                      : "bg-gray-100"
                      }`}
                  >
                    <div className="flex items-center gap-2 mb-1">
                      {msg.role === "user" ? (
                        <UserOutlined />
                      ) : (
                        <RobotOutlined />
                      )}
                      <span className="text-sm font-bold">
                        {msg.role === "user" ? "用户" : "AI"}
                      </span>
                      {msg.metadata?.intent && (
                        <Tag size="small">
                          {intentOptions.find(
                            (o) => o.value === msg.metadata.intent
                          )?.label || msg.metadata.intent}
                        </Tag>
                      )}
                    </div>
                    <div className="whitespace-pre-wrap">{msg.content}</div>
                    {msg.metadata?.retrievedDocuments !== undefined && (
                      <div className="mt-2 text-xs text-gray-500">
                        检索到 {msg.metadata.retrievedDocuments} 个相关文档
                      </div>
                    )}
                  </div>
                </div>
              ))}
              {loading && (
                <div className="flex justify-start">
                  <div className="bg-gray-100 p-3 rounded-lg">
                    <Spin size="small" />
                    <span className="ml-2 text-gray-500">思考中...</span>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          )}
        </Card>

        {/* 输入区域 */}
        <div className="flex gap-2">
          <TextArea
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="输入问题，Ctrl+Enter 发送"
            rows={2}
            className="flex-1"
          />
          <Button
            type="primary"
            icon={<SendOutlined />}
            onClick={handleSend}
            loading={loading}
            className="self-end"
          >
            发送
          </Button>
        </div>
      </div>
    </div>
  );
}
