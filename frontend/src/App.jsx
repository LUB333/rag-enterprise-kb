import { BrowserRouter, Routes, Route, Link } from "react-router-dom";
import { Layout, Menu, theme } from "antd";
import {
  DashboardOutlined,
  DatabaseOutlined,
  MessageOutlined,
} from "@ant-design/icons";
import SystemStatus from "./pages/SystemStatus";
import KnowledgeBase from "./pages/KnowledgeBase";
import Chat from "./pages/Chat";

const { Header, Sider, Content } = Layout;

function App() {
  const {
    token: { colorBgContainer, borderRadiusLG },
  } = theme.useToken();

  const menuItems = [
    {
      key: "/",
      icon: <DashboardOutlined />,
      label: <Link to="/">系统状态</Link>,
    },
    {
      key: "/kb",
      icon: <DatabaseOutlined />,
      label: <Link to="/kb">知识库</Link>,
    },
    {
      key: "/chat",
      icon: <MessageOutlined />,
      label: <Link to="/chat">智能问答</Link>,
    },
  ];

  return (
    <BrowserRouter>
      <Layout className="min-h-screen">
        <Sider trigger={null} theme="light">
          <div className="p-4 text-center">
            <h1 className="text-lg font-bold text-blue-600">RAG 知识库</h1>
          </div>
          <Menu
            mode="inline"
            defaultSelectedKeys={["/"]}
            items={menuItems}
          />
        </Sider>
        <Layout>
          <Header
            style={{ background: colorBgContainer }}
            className="flex items-center px-6 shadow-sm"
          >
            <h2 className="text-lg font-semibold">企业知识库系统</h2>
          </Header>
          <Content
            style={{
              margin: "24px 16px",
              padding: 24,
              minHeight: 280,
              background: colorBgContainer,
              borderRadius: borderRadiusLG,
            }}
          >
            <Routes>
              <Route path="/" element={<SystemStatus />} />
              <Route path="/kb" element={<KnowledgeBase />} />
              <Route path="/chat" element={<Chat />} />
            </Routes>
          </Content>
        </Layout>
      </Layout>
    </BrowserRouter>
  );
}

export default App;
