# ============================================================
# DIY 装机系统 后端 Dockerfile (Python/FastAPI)
# 单阶段构建，使用预编译 wheel，无需 gcc 编译
# ============================================================
FROM python:3.12-slim

WORKDIR /app

# 不安装 gcc，依赖预编译 wheel（cryptography 有 manylinux wheel）
# 仅设置时区
ENV TZ=Asia/Shanghai
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# 创建非 root 用户
RUN useradd -r -u 1001 appuser

# 安装依赖（使用清华镜像源，解决 VM 容器内 pypi.org 访问超时问题）
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    -i https://pypi.tuna.tsinghua.edu.cn/simple \
    --trusted-host pypi.tuna.tsinghua.edu.cn

# 复制应用代码
COPY --chown=appuser:appuser . .

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

USER appuser

EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
