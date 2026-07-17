# ============================================================
# DIY 装机系统 前端 Dockerfile (预构建 dist + Nginx)
# 使用 nginx:latest (虚拟机已缓存)，直接托管本地构建的 dist/
# ============================================================
FROM nginx:latest

# 复制自定义 Nginx 配置
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 复制本地预构建的前端产物
COPY dist/ /usr/share/nginx/html/

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD wget -qO- http://localhost/ || exit 1

CMD ["nginx", "-g", "daemon off;"]
