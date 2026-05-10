@echo off
chcp 65001 >nul
echo ========================================
echo   RAG 企业知识库 - 服务重启工具
echo ========================================
echo.

:: 关闭现有服务
echo [1/4] 正在关闭现有服务...

:: 关闭后端 (端口 8000)
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000') do (
    taskkill /F /PID %%a >nul 2>&1
    echo       已关闭后端服务 (PID: %%a)
)

:: 关闭前端 (端口 5173)
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5173') do (
    taskkill /F /PID %%a >nul 2>&1
    echo       已关闭前端服务 (PID: %%a)
)

echo.
echo [2/4] 等待端口释放...
timeout /t 2 /nobreak >nul

:: 启动后端
echo [3/4] 正在启动后端服务...
start "后端服务" cmd /k "cd /d F:\desktop\Learn\project\rag-enterprise-kb\backend && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000"

echo       后端启动中，请等待...
timeout /t 5 /nobreak >nul

:: 启动前端
echo [4/4] 正在启动前端服务...
start "前端服务" cmd /k "cd /d F:\desktop\Learn\project\rag-enterprise-kb\frontend && npm run dev"

echo       前端启动中，请等待...
timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo   服务启动完成！
echo ========================================
echo.
echo 访问地址：
echo   前端界面: http://localhost:5173/
echo   后端API:  http://localhost:8000/
echo   API文档:  http://localhost:8000/docs
echo.
pause
