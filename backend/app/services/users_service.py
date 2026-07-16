"""用户业务逻辑层 - 包含验证、密码处理和事务控制"""

from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from crud.users_crud import UserCRUD
from utils.password_utils import hash_password, verify_password_stored
from schemas.schemas import UserCreate, PasswordUpdate


class UserService:
    """用户业务逻辑"""
    
    @staticmethod
    def create_user(db: Session, user_data: UserCreate):
        """
        创建用户的完整业务流程
        
        步骤：
        1. 验证用户名/邮箱唯一性
        2. 密码哈希处理
        3. 创建用户对象并事务提交
        """
        # 1. 检查用户名是否已存在
        existing_user = UserCRUD.get_user_by_username(db, user_data.username)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已被使用"
            )
        
        # 2. 检查邮箱是否已存在（虽然 schema 有唯一约束，再次确认）
        email_exists = UserCRUD.get_user_by_email(db, user_data.email)
        if email_exists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="该邮箱已被注册"
            )
        
        # 3. 密码哈希处理
        hashed_pwd, salt = hash_password(user_data.password)
        
        # 4. 创建用户对象（不立即 commit）
        user_obj = UserCRUD.create_user_obj(db, {
            'username': user_data.username,
            'password': f"{salt.hex()}:{hashed_pwd}",  # 存储格式
            'email': user_data.email
        })
        
        # 5. 提交事务
        try:
            db.commit()
            db.refresh(user_obj)  # 获取自增 ID
            return user_obj
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"创建用户失败：{str(e)}"
            )

    @staticmethod
    def update_password(db: Session, user_id: int, password_data: PasswordUpdate):
        """修改密码"""
        # 1. 查找用户
        user = UserCRUD.get_user_by_id(db, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        
        # 2. 验证原密码
        stored_pwd = user.password
        if not verify_password_stored(password_data.old_password, stored_pwd):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="原密码错误"
            )
        
        # 3. 设置新密码（哈希）
        new_hashed_pwd, salt = hash_password(password_data.new_password)
        UserCRUD.hash_and_update_password(db, user, new_hashed_pwd, salt)
        
        # 4. 提交事务
        try:
            db.commit()
            return {"message": "密码修改成功"}
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"密码修改失败：{str(e)}"
            )

    @staticmethod
    def delete_user(db: Session, user_id: int) -> dict:
        """删除用户"""
        deleted = UserCRUD.delete_user(db, user_id)
        
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        
        # 提交事务
        try:
            db.commit()
            return {"message": f"用户 {user_id} 已删除"}
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"删除失败：{str(e)}"
            )

    @staticmethod
    def get_user_list(db: Session, skip: int = 0, limit: int = 20):
        """获取用户列表（分页）"""
        users = UserCRUD.list_users(db, skip=skip, limit=limit)
        total = UserCRUD.count_users(db)
        
        return {
            "items": users,
            "total": total,
            "page": skip // limit + 1,
            "pages": (total + limit - 1) // limit if limit > 0 else 1
        }
