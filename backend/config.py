"""
Arena Clash 配置管理
使用 pydantic-settings 从 .env 文件加载配置
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # 数据库 - MySQL
    DATABASE_URL: str = "mysql+asyncmy://arena_admin:arena_pass_2026@localhost:3306/arena_clash"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT
    SECRET_KEY: str = "dev_secret_0123456789abcdef0123456789abcdef0123456789abcdef0123"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # CORS（生产环境设置具体源）
    CORS_ORIGIN: str = "http://localhost:8083"

    # 应用
    APP_ENV: str = "development"
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = "../.env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()