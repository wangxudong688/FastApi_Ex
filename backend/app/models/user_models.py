"""用户模型定义 - SQLAlchemy ORM"""

from sqlalchemy import Column, Integer, String, DateTime, func, CheckConstraint
from database import Base


class User(Base):
    """用户表模型"""
    
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 基本字段
    username = Column(String(50), unique=True, index=True, nullable=False)
    
    # 密码字段：存储格式为 salt_hex:hash_hex
    password = Column(String(256), nullable=False)  # 增加长度以适应 SHA-256 哈希
    
    email = Column(String(100), unique=True, index=True, nullable=False)
    
    # 时间戳字段
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), default=func.now())
    
    # 添加检查约束（确保密码不为空）
    __table_args__ = (
        CheckConstraint("length(password) > 0", name="check_password_not_empty"),
    )
