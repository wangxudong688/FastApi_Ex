from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database import get_db
from schemas.schemas import UserCreate, UserResponse
from services.users_service import UserService

# 创建路由器
router = APIRouter(prefix="/users", tags=["用户"])

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    创建用户接口
    
    请求示例：
    POST /users/
    {
        "username": "张三",
        "password": "123456"
        "email": "123@qq.com"
    }
    """
    # 调用业务层创建用户
    return UserService.create_user(db, user_data)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    """通过 ID 获取单个用户详情"""
    return await UserService.get_by_id(db, user_id)

