
from pathlib import Path
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Vocabulary API"
    VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    RELOAD: bool = True

    BASE_DIR: Path = Path(__file__).resolve().parent

    DATA_DIR: Path = BASE_DIR / "data"

    DB_PATH: Path = DATA_DIR / "vocab.db"

    DATABASE_URL: str = f"sqlite:///{DB_PATH}"

    DATABASE_CONNECT_ARGS: dict = {
        "check_same_thread": False
    }

    LOG_LEVEL: str = "INFO"
    LOG_FILE: Path = BASE_DIR / "logs" / "app.log"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()

# ============ 配置说明 ============
"""
使用说明：
1. 可以通过 settings.DATABASE_URL 访问数据库连接地址
2. 可以通过 settings.DEBUG 判断当前是否为调试模式
3. 可以通过 settings.BASE_DIR 获取项目根目录

环境变量覆盖示例：
在项目根目录创建 .env 文件：
    DEBUG=False
    PORT=8080
    DATABASE_URL=sqlite:///./production.db
"""

# 打印配置信息（调试用）
if settings.DEBUG:
    print("=" * 50)
    print("📋 当前配置信息：")
    print(f"  - 项目名称: {settings.PROJECT_NAME}")
    print(f"  - 版本: {settings.VERSION}")
    print(f"  - 数据库路径: {settings.DB_PATH}")
    print(f"  - 数据库URL: {settings.DATABASE_URL}")
    print(f"  - 调试模式: {settings.DEBUG}")
    print(f"  - 监听地址: {settings.HOST}:{settings.PORT}")
    print("=" * 50)



