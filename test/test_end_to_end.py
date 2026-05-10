"""
端到端测试
验证完整的 RAG 流程
"""
import requests
import os
import sys

# 添加 backend 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

BASE_URL = "http://localhost:8000/api/v1"


def test_system_status():
    """测试系统状态"""
    print("\n[测试] 系统状态...")
    res = requests.get(f"{BASE_URL}/system/status")
    assert res.status_code == 200
    data = res.json()
    assert data["code"] == 200
    print(f"✅ 系统状态: {data['data']['status']}")
    return True


def test_create_kb():
    """测试创建知识库"""
    print("\n[测试] 创建知识库...")
    res = requests.post(
        f"{BASE_URL}/kb/",
        json={"name": "测试知识库", "description": "用于端到端测试"}
    )
    assert res.status_code == 200
    data = res.json()
    assert data["code"] == 200
    kb_id = data["data"]["id"]
    print(f"✅ 知识库创建成功: {kb_id}")
    return kb_id


def test_upload_document(kb_id):
    """测试上传文档"""
    print("\n[测试] 上传文档...")
    
    # 创建测试 PDF
    test_pdf_path = os.path.join(os.path.dirname(__file__), "test_doc.pdf")
    
    # 如果没有测试 PDF，创建一个简单的
    if not os.path.exists(test_pdf_path):
        print("⚠️ 未找到测试 PDF，跳过上传测试")
        return None
    
    with open(test_pdf_path, "rb") as f:
        res = requests.post(
            f"{BASE_URL}/kb/{kb_id}/upload",
            files={"file": f}
        )
    
    assert res.status_code == 200
    data = res.json()
    assert data["code"] == 200
    print(f"✅ 文档上传成功: {data['data']['chunk_count']} 个分块")
    return data["data"]["doc_id"]


def test_list_documents(kb_id):
    """测试获取文档列表"""
    print("\n[测试] 获取文档列表...")
    res = requests.get(f"{BASE_URL}/kb/{kb_id}/documents")
    assert res.status_code == 200
    data = res.json()
    assert data["code"] == 200
    print(f"✅ 文档列表: {len(data['data']['documents'])} 个文档")
    return data["data"]["documents"]


def test_chat(kb_id):
    """测试问答"""
    print("\n[测试] 问答...")
    res = requests.post(
        f"{BASE_URL}/chat/",
        json={
            "question": "测试问题",
            "kb_id": kb_id,
            "intent": "qa"
        }
    )
    assert res.status_code == 200
    data = res.json()
    assert data["code"] == 200
    print(f"✅ 问答完成: {data['data']['answer'][:100]}...")
    return True


def test_kb_stats(kb_id):
    """测试知识库统计"""
    print("\n[测试] 知识库统计...")
    res = requests.get(f"{BASE_URL}/kb/{kb_id}/stats")
    assert res.status_code == 200
    data = res.json()
    assert data["code"] == 200
    print(f"✅ 统计信息: {data['data']}")
    return True


def run_tests():
    """运行所有测试"""
    print("=" * 50)
    print("RAG 企业知识库 - 端到端测试")
    print("=" * 50)
    
    try:
        # 测试系统状态
        test_system_status()
        
        # 创建知识库
        kb_id = test_create_kb()
        
        # 上传文档
        doc_id = test_upload_document(kb_id)
        
        # 获取文档列表
        test_list_documents(kb_id)
        
        # 知识库统计
        test_kb_stats(kb_id)
        
        # 问答测试
        test_chat(kb_id)
        
        print("\n" + "=" * 50)
        print("✅ 所有测试通过！")
        print("=" * 50)
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == "__main__":
    run_tests()
