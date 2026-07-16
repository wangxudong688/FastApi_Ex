# backend/app/db/database.py

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config import settings

# 1. 创建数据库引擎（连接数据库）
# SQLite文件会创建在 app/data/vocab.db
engine = create_engine(
    url=settings.DATABASE_URL,  # 数据库文件路径
    connect_args=settings.DATABASE_CONNECT_ARGS  # SQLite专用参数
)

# 2. 创建会话工厂（用于操作数据库）
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. 创建模型基类（所有模型都要继承它）
Base = declarative_base()

# 4. 获取数据库会话（FastAPI依赖注入用）
def get_db():
    db = SessionLocal()
    try:
        yield db  # 把数据库会话交给API使用
    finally:
        db.close()  # 用完关闭