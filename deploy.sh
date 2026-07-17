#!/bin/bash
# ============================================================
# DIY 装机系统 一键部署脚本
# 在虚拟机 (192.168.183.128) 上执行
# 前置条件：已安装 docker、docker-compose，MySQL 已在 Docker 中运行
# ============================================================
set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

info()  { echo -e "${GREEN}[INFO]${NC} $1"; }
warn()  { echo -e "${YELLOW}[WARN]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; }

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_DIR"

info "当前项目目录: $PROJECT_DIR"

# ============================================================
# 步骤1: 检查 Docker 环境
# ============================================================
info "检查 Docker 环境..."
if ! command -v docker &> /dev/null; then
    error "未安装 docker，请先安装 Docker"
    exit 1
fi
if ! docker compose version &> /dev/null; then
    error "未安装 docker compose 插件，请先安装"
    exit 1
fi
info "Docker 环境检查通过 ✓"

# ============================================================
# 步骤2: 初始化数据库
# ============================================================
info "开始初始化数据库 diy_pc..."

MYSQL_CONTAINER=$(docker ps --filter "name=mysql" --filter "ancestor=mysql" --format "{{.Names}}" 2>/dev/null | head -1)
if [ -z "$MYSQL_CONTAINER" ]; then
    # 尝试通过镜像匹配
    MYSQL_CONTAINER=$(docker ps --format "{{.Names}}\t{{.Image}}" | grep -i mysql | awk '{print $1}' | head -1)
fi

if [ -z "$MYSQL_CONTAINER" ]; then
    warn "未找到运行中的 MySQL 容器，尝试通过 mysql 客户端初始化..."
    if command -v mysql &> /dev/null; then
        mysql -h 127.0.0.1 -u root -p"Ykj123456.@MySQL" < init.sql
    else
        error "未找到 MySQL 容器，也未安装 mysql 客户端，请确认 MySQL 已运行"
        exit 1
    fi
else
    info "找到 MySQL 容器: $MYSQL_CONTAINER"
    docker exec -i "$MYSQL_CONTAINER" mysql -u root -p"Ykj123456.@MySQL" < init.sql
fi
info "数据库初始化完成 ✓"

# ============================================================
# 步骤3: 构建并启动服务
# ============================================================
info "构建并启动 Docker 服务..."
docker compose down --remove-orphans 2>/dev/null || true
docker compose build --no-cache
docker compose up -d

info "等待服务启动..."
sleep 10

# ============================================================
# 步骤4: 健康检查
# ============================================================
info "执行健康检查..."

# 检查后端
for i in $(seq 1 6); do
    if curl -sf http://localhost:8000/health &> /dev/null; then
        info "后端服务健康 ✓"
        break
    fi
    warn "等待后端启动... ($i/6)"
    sleep 5
done

# 检查前端
for i in $(seq 1 6); do
    if curl -sf http://localhost/ &> /dev/null; then
        info "前端服务健康 ✓"
        break
    fi
    warn "等待前端启动... ($i/6)"
    sleep 5
done

# ============================================================
# 步骤5: 输出结果
# ============================================================
echo ""
echo "============================================================"
info "🎉 DIY 装机系统部署完成！"
echo "============================================================"
echo ""
echo "  前端页面:  http://192.168.183.128/"
echo "  后端 API:  http://192.168.183.128:8000/"
echo "  API 文档:  http://192.168.183.128:8000/docs"
echo ""
echo "  查看日志:  docker compose logs -f"
echo "  停止服务:  docker compose down"
echo "  重启服务:  docker compose restart"
echo "============================================================"
