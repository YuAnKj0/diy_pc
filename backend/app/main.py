"""DIY 装机系统 API 主应用入口。"""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import builds, categories, components

# 配置日志
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="DIY 装机系统后端 API —— 配件管理、装机方案、兼容性检查",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS 跨域配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(categories.router)
app.include_router(components.router)
app.include_router(builds.router)


@app.get("/", tags=["健康检查"], summary="根路径")
def root():
    """API 根路径，返回基本信息。"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
    }


@app.get("/health", tags=["健康检查"], summary="健康检查")
def health():
    """健康检查端点。"""
    return {"status": "ok"}


@app.on_event("startup")
def on_startup():
    """应用启动时打印配置信息。"""
    logger.info("DIY 装机系统 API 启动中...")
    logger.info("数据库地址: %s:%s/%s", settings.DB_HOST, settings.DB_PORT, settings.DB_NAME)
    logger.info("API 文档: /docs")
