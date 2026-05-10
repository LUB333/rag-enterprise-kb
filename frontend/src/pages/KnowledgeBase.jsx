/**
 * 知识库管理页面
 */
import { useState, useEffect } from "react";
import {
  Card,
  Button,
  Input,
  List,
  Modal,
  Form,
  message,
  Upload,
  Spin,
  Tag,
  Popconfirm,
} from "antd";
import {
  PlusOutlined,
  UploadOutlined,
  DeleteOutlined,
  FileTextOutlined,
} from "@ant-design/icons";
import {
  createKnowledgeBase,
  listKnowledgeBases,
  uploadDocument,
  listDocuments,
  deleteDocument,
} from "../services/api";

export default function KnowledgeBase() {
  const [kbs, setKbs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [modalVisible, setModalVisible] = useState(false);
  const [selectedKb, setSelectedKb] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [form] = Form.useForm();

  useEffect(() => {
    fetchKbs();
  }, []);

  async function fetchKbs() {
    setLoading(true);
    try {
      const res = await listKnowledgeBases();
      if (res.code === 200) {
        setKbs(res.data.knowledge_bases || []);
      }
    } catch (e) {
      message.error("获取知识库失败");
    } finally {
      setLoading(false);
    }
  }

  async function handleCreate(values) {
    try {
      const res = await createKnowledgeBase(values.name, values.description);
      if (res.code === 200) {
        message.success("创建成功");
        setModalVisible(false);
        form.resetFields();
        fetchKbs();
      }
    } catch (e) {
      message.error("创建失败");
    }
  }

  async function handleSelectKb(kb) {
    setSelectedKb(kb);
    fetchDocuments(kb.id);
  }

  async function fetchDocuments(kbId) {
    try {
      const res = await listDocuments(kbId);
      if (res.code === 200) {
        setDocuments(res.data.documents || []);
      }
    } catch (e) {
      message.error("获取文档失败");
    }
  }

  async function handleUpload(file) {
    if (!selectedKb) {
      message.warning("请先选择知识库");
      return false;
    }

    setUploading(true);
    try {
      const res = await uploadDocument(selectedKb.id, file);
      if (res.code === 200) {
        message.success(`上传成功：${res.data.chunk_count} 个分块`);
        fetchDocuments(selectedKb.id);
      } else {
        message.error(res.message);
      }
    } catch (e) {
      message.error("上传失败");
    } finally {
      setUploading(false);
    }
    return false;
  }

  async function handleDeleteDoc(docId) {
    try {
      const res = await deleteDocument(selectedKb.id, docId);
      if (res.code === 200) {
        message.success("删除成功");
        fetchDocuments(selectedKb.id);
      }
    } catch (e) {
      message.error("删除失败");
    }
  }

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">知识库管理</h1>
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={() => setModalVisible(true)}
        >
          新建知识库
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* 知识库列表 */}
        <div className="md:col-span-1">
          <Card title="知识库列表" loading={loading}>
            <List
              dataSource={kbs}
              renderItem={(kb) => (
                <List.Item
                  className={`cursor-pointer hover:bg-gray-50 ${
                    selectedKb?.id === kb.id ? "bg-blue-50" : ""
                  }`}
                  onClick={() => handleSelectKb(kb)}
                >
                  <List.Item.Meta
                    title={kb.name}
                    description={
                      <div>
                        <p className="text-gray-500">{kb.description}</p>
                        <Tag>文档：{kb.document_count}</Tag>
                      </div>
                    }
                  />
                </List.Item>
              )}
            />
          </Card>
        </div>

        {/* 文档列表 */}
        <div className="md:col-span-2">
          {selectedKb ? (
            <Card
              title={`${selectedKb.name} - 文档列表`}
              extra={
                <Upload beforeUpload={handleUpload} showUploadList={false}>
                  <Button icon={<UploadOutlined />} loading={uploading}>
                    上传 PDF
                  </Button>
                </Upload>
              }
            >
              <List
                dataSource={documents}
                renderItem={(doc) => (
                  <List.Item
                    actions={[
                      <Popconfirm
                        title="确认删除？"
                        onConfirm={() => handleDeleteDoc(doc.id)}
                      >
                        <Button icon={<DeleteOutlined />} danger size="small">
                          删除
                        </Button>
                      </Popconfirm>,
                    ]}
                  >
                    <List.Item.Meta
                      icon={<FileTextOutlined />}
                      title={doc.filename}
                      description={
                        <div>
                          <Tag color="green">{doc.status}</Tag>
                          <Tag>{doc.chunk_count} 个分块</Tag>
                        </div>
                      }
                    />
                  </List.Item>
                )}
              />
            </Card>
          ) : (
            <Card>
              <div className="text-center text-gray-400 py-12">
                <p>请选择左侧知识库查看文档</p>
              </div>
            </Card>
          )}
        </div>
      </div>

      {/* 创建知识库弹窗 */}
      <Modal
        title="新建知识库"
        open={modalVisible}
        onOk={() => form.submit()}
        onCancel={() => setModalVisible(false)}
      >
        <Form form={form} onFinish={handleCreate} layout="vertical">
          <Form.Item
            name="name"
            label="名称"
            rules={[{ required: true, message: "请输入名称" }]}
          >
            <Input placeholder="知识库名称" />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea placeholder="知识库描述" rows={3} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
