"""应用配置模块，从环境变量读取配置。"""
import os
from functools import lru_cache
from urllib.parse import quote_plus


class Settings:
    """应用配置，通过环境变量注入，提供合理默认值。"""

    # 数据库配置
    DB_HOST: str = os.getenv("DB_HOST", "192.168.183.128")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_USER: str = os.getenv("DB_USER", "root")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "Ykj123456.@MySQL")
    DB_NAME: str = os.getenv("DB_NAME", "diy_pc")

    # 应用配置
    APP_NAME: str = "DIY 装机系统 API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"

    # CORS 配置
    CORS_ORIGINS: list[str] = ["*"]

    @property
    def database_url(self) -> str:
        """构建 MySQL 数据库连接 URL，对密码做 URL 编码以支持特殊字符。"""
        password = quote_plus(self.DB_PASSWORD)
        return (
            f"mysql+pymysql://{self.DB_USER}:{password}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            f"?charset=utf8mb4"
        )


@lru_cache
def get_settings() -> Settings:
    """单例方式获取配置，避免重复读取环境变量。"""
    return Settings()


settings = get_settings()
