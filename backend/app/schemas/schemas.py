"""Pydantic Schema 定义 - 包含数据验证规则（无需外部依赖）"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional
import re
from datetime import datetime


class UserCreate(BaseModel):
    """创建用户请求 schema"""
    
    username: str = Field(
        ..., 
        min_length=3, 
        max_length=50,
        pattern=r'^[a-zA-Z][a-zA-Z0-9_]{2,}$',
        description="用户名（3-50 位，字母开头）"
    )
    
    password: str = Field(
        ..., 
        min_length=8, 
        max_length=128,
        description="密码（至少 8 位）"
    )
    
    email: str = Field(..., description="电子邮箱地址")
    
    @field_validator('username')
    @classmethod
    def validate_username(cls, v):
        if not v[0].isalpha():
            raise ValueError("用户名必须以字母开头")
        return v
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        """使用正则表达式验证邮箱格式"""
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, v):
            raise ValueError("邮箱格式不正确")
        return v


class UserUpdate(BaseModel):
    """更新用户请求 schema - 字段可选"""
    
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[str] = None
    
    @field_validator('username')
    @classmethod
    def validate_username(cls, v):
        if v is not None and v and not v[0].isalnum():
            raise ValueError("用户名必须以字母或数字开头")
        return v


class UserResponse(BaseModel):
    """用户响应 schema"""
    
    id: int
    username: str
    email: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class PasswordUpdate(BaseModel):
    """密码修改请求 schema"""
    
    old_password: str = Field(..., description="原密码")
    new_password: str = Field(
        ..., 
        min_length=8, 
        max_length=128, 
        description="新密码（至少 8 位）"
    )


class APIResponse(BaseModel):
    """统一 API 响应格式"""
    
    code: int = 0
    message: str = "success"
    data: Optional[dict] = None
    
    @classmethod
    def success(cls, data=None, message="成功"):
        return cls(code=200, message=message, data=data)
    
    @classmethod
    def error(cls, code: int, message: str):
        return cls(code=code, message=message, data=None)


class ErrorResponse(BaseModel):
    """错误响应 schema"""
    
    error_code: int
    message: str
    detail: Optional[str] = None
    
    @classmethod
    def from_exception(cls, exc, detail=None):
        status = getattr(exc, 'status_code', 500)
        return cls(
            error_code=status,
            message=getattr(exc, 'detail', 'Internal Error'),
            detail=detail
        )


class BatchCreateResponse(BaseModel):
    """批量创建响应"""
    
    success_count: int = 0
    failed_count: int = 0
    errors: list[str] = []
