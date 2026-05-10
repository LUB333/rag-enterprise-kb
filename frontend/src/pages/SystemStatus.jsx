/**
 * 系统状态页面
 */
import { useState, useEffect } from "react";
import { Card, Spin, Tag, Statistic, Row, Col } from "antd";
import { CheckCircleOutlined, CloseCircleOutlined } from "@ant-design/icons";
import { getSystemStatus } from "../services/api";

export default function SystemStatus() {
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 5000);
    return () => clearInterval(interval);
  }, []);

  async function fetchStatus() {
    try {
      const res = await getSystemStatus();
      if (res.code === 200) {
        setStatus(res.data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <Spin size="large" />
      </div>
    );
  }

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-6">系统状态</h1>

      {status ? (
        <>
          <Row gutter={16} className="mb-6">
            <Col span={8}>
              <Card>
                <Statistic
                  title="服务状态"
                  value={status.status === "running" ? "运行中" : "异常"}
                  valueStyle={{
                    color: status.status === "running" ? "#3f8600" : "#cf1322",
                  }}
                  prefix={
                    status.status === "running" ? (
                      <CheckCircleOutlined />
                    ) : (
                      <CloseCircleOutlined />
                    )
                  }
                />
              </Card>
            </Col>
            <Col span={8}>
              <Card>
                <Statistic title="版本" value={status.version} />
              </Card>
            </Col>
            <Col span={8}>
              <Card>
                <Statistic
                  title="API Key"
                  value={status.api_key_configured ? "已配置" : "未配置"}
                  valueStyle={{
                    color: status.api_key_configured ? "#3f8600" : "#cf1322",
                  }}
                />
              </Card>
            </Col>
          </Row>

          <Card title="服务详情" className="mb-6">
            <p>
              <strong>向量数据库：</strong>
              <Tag color={status.vector_db_connected ? "green" : "red"}>
                {status.vector_db_connected ? "已连接" : "未连接"}
              </Tag>
            </p>
            <p>
              <strong>知识库数量：</strong>
              {status.knowledge_base_count || 0}
            </p>
            <p>
              <strong>文档数量：</strong>
              {status.document_count || 0}
            </p>
          </Card>
        </>
      ) : (
        <Card>
          <p className="text-red-500">无法连接到后端服务</p>
          <p>请确保后端服务已启动（http://localhost:8000）</p>
        </Card>
      )}
    </div>
  );
}
