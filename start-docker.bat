@echo off
chcp 65001 >nul
setlocal

set "PROJECT_DIR=%~dp0"

echo ============================================
echo   乡村教师AI Agent - Docker 启动
echo ============================================
echo.

if not exist "%PROJECT_DIR%.env" (
    echo [!] 未找到 .env 配置文件
    echo [!] 请复制 .env.example 为 .env 并填入API密钥
    echo     copy .env.example .env
    echo.
    pause
    exit /b 1
)

echo [1/2] 构建 Docker 镜像...
docker compose -f "%PROJECT_DIR%docker\docker-compose.yml" build
if %errorlevel% neq 0 (
    echo [!] 构建失败，请检查 Docker 是否运行
    pause
    exit /b 1
)

echo.
echo [2/2] 启动所有服务...
docker compose -f "%PROJECT_DIR%docker\docker-compose.yml" up -d
if %errorlevel% neq 0 (
    echo [!] 启动失败
    pause
    exit /b 1
)

echo.
echo ============================================
echo   所有服务已启动！
echo ============================================
echo.
echo   教师端前端:  http://localhost:3000
echo   教师端后端:  http://localhost:8000/docs
echo   学生端前端:  http://localhost:3001
echo   学生端后端:  http://localhost:8001/docs
echo   Qdrant:      http://localhost:6333/dashboard
echo.
echo   查看日志:    docker compose -f docker\docker-compose.yml logs -f
echo   停止服务:    docker compose -f docker\docker-compose.yml down
echo ============================================
pause
