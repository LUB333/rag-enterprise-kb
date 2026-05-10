@echo off
chcp 65001 >nul
echo ========================================
echo   RAG 企业知识库 - 服务关闭工具
echo ========================================
echo.

echo [1/2] 正在关闭后端服务 (端口 8000)...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000') do (
    taskkill /F /PID %%a >nul 2>&1
    echo       已关闭后端服务 (PID: %%a)
)

echo.
echo [2/2] 正在关闭前端服务 (端口 5173)...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5173') do (
    taskkill /F /PID %%a >nul 2>&1
    echo       已关闭前端服务 (PID: %%a)
)

echo.
echo ========================================
echo   所有服务已关闭！
echo ========================================
pause
