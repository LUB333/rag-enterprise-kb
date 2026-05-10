# RAG 企业知识库

基于 RAG (Retrieval-Augmented Generation) 技术的企业知识库问答系统。支持上传 PDF 文档创建知识库，通过 AI 智能检索并生成答案。

## 功能特性

- 📚 **文档管理** - 上传、存储和管理 PDF 文档
- 🗂️ **知识库分类** - 按类别创建多个知识库
- 💬 **智能问答** - 基于知识库内容进行 AI 问答
- 🔍 **多意图分析** - 支持问答/SWOT/总结/对比等分析模式
- 💾 **对话管理** - 保存对话历史，支持继续对话

## 技术栈

### 前端
- React 19
- Ant Design 6
- TailwindCSS 4
- Vite
- React Router

### 后端
- Python FastAPI
- LangChain
- ChromaDB (向量数据库)
- DashScope SDK (通义千问)

## 项目结构

```
rag-enterprise-kb/
├── backend/                    # 后端服务
│   ├── app/
│   │   ├── api/               # API 路由
│   │   │   └── v1/endpoints/   # 端点定义
│   │   ├── core/              # 核心模块
│   │   │   ├── config.py      # 配置管理
│   │   │   └── exceptions.py   # 异常处理
│   │   ├── models/            # 数据模型
│   │   ├── services/          # 业务服务
│   │   │   ├── document_processor.py  # 文档处理
│   │   │   ├── embedding.py          # 向量化
│   │   │   ├── llm_service.py        # LLM 服务
│   │   │   ├── rag_service.py         # RAG 核心
│   │   │   └── vector_store.py        # 向量存储
│   │   └── utils/             # 工具函数
│   ├── data/                  # 数据存储
│   │   ├── chroma_db/        # 向量数据库
│   │   └── pdfs/             # PDF 文件
│   └── main.py               # FastAPI 入口
├── frontend/                   # 前端应用
│   └── src/
│       ├── pages/            # 页面组件
│       │   ├── Chat.jsx              # 问答页面
│       │   ├── KnowledgeBase.jsx     # 知识库管理
│       │   └── SystemStatus.jsx      # 系统状态
│       ├── services/         # API 服务
│       └── App.jsx           # 应用入口
├── .env.example              # 环境变量模板
├── restart.bat               # 服务启动脚本
└── stop.bat                 # 服务停止脚本
```

## 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd rag-enterprise-kb
```

### 2. 配置环境变量

复制环境变量模板文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 DashScope API Key：

```env
DASHSCOPE_API_KEY=your-api-key-here
```

> 获取 API Key：https://dashscope.aliyun.com/

### 3. 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 4. 安装前端依赖

```bash
cd frontend
npm install
```

### 5. 启动服务

#### 方式一：使用脚本（Windows）

双击 `restart.bat` 或在终端运行：

```bash
restart.bat
```

#### 方式二：手动启动

**后端：**

```bash
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**前端（另开终端）：**

```bash
cd frontend
npm run dev
```

### 6. 访问应用

- 前端界面：http://localhost:5173/
- 后端 API：http://localhost:8000/
- API 文档：http://localhost:8000/docs

## 使用说明

### 1. 创建知识库

1. 点击左侧菜单「知识库」
2. 点击「新建知识库」按钮
3. 输入名称和描述
4. 点击确认创建

### 2. 上传文档

1. 在知识库列表中点击选择目标知识库
2. 点击「上传 PDF」按钮
3. 选择要上传的 PDF 文件
4. 系统自动解析并分块存储

### 3. 智能问答

1. 点击左侧菜单「智能问答」
2. 选择知识库（下拉框）
3. 选择问答模式（问答/SWOT/总结/对比）
4. 输入问题并发送
5. 查看 AI 生成的回答

## API 接口

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/` | 服务状态 |
| GET | `/health` | 健康检查 |
| GET | `/api/v1/system/status` | 系统状态 |
| POST | `/api/v1/knowledge-base` | 创建知识库 |
| GET | `/api/v1/knowledge-base` | 获取知识库列表 |
| POST | `/api/v1/knowledge-base/{id}/document` | 上传文档 |
| GET | `/api/v1/knowledge-base/{id}/documents` | 获取文档列表 |
| DELETE | `/api/v1/knowledge-base/{id}/document/{doc_id}` | 删除文档 |
| POST | `/api/v1/chat` | 问答 |

## 环境变量说明

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| DASHSCOPE_API_KEY | 阿里云 DashScope API Key | - |
| CHROMA_DB_PATH | 向量数据库存储路径 | ./data/chroma_db |
| UPLOAD_DIR | PDF 文件存储路径 | ./data/pdfs |
| HOST | 服务监听地址 | 0.0.0.0 |
| PORT | 服务监听端口 | 8000 |
| DEBUG | 调试模式 | True |

## 开发说明

### 端口说明

- **8000** - 后端 FastAPI 服务
- **5173** - 前端 Vite 开发服务器

### 数据存储

- `backend/data/chroma_db/` - ChromaDB 向量数据库文件
- `backend/data/pdfs/` - 用户上传的 PDF 文件

> 注意：这些目录包含运行时数据，不应提交到 Git

## License

MIT
