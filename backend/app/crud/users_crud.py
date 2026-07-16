"""用户数据访问层 - 只提供数据库操作，不处理业务逻辑和事务"""

from sqlalchemy.orm import Session
from models.user_models import User
from typing import Optional, List


class UserCRUD:
    """纯数据操作类 - 不包含 commit/rollback"""

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """根据 ID 查询用户"""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_user_by_username(db: Session, username: str) -> Optional[User]:
        """根据用户名查询用户"""
        return db.query(User).filter(User.username == username).first()

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """根据邮箱查询用户"""
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def list_users(
        db: Session, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[User]:
        """获取用户列表（分页）"""
        return db.query(User).offset(skip).limit(limit).all()

    @staticmethod
    def count_users(db: Session) -> int:
        """统计用户总数"""
        return db.query(User).count()

    # ==================== 写入操作 ====================
    
    @staticmethod
    def create_user_obj(db: Session, user_data: dict) -> User:
        """创建 User 对象（不 commit）"""
        db_user = User(**user_data)
        db.add(db_user)
        return db_user  # 返回待添加的对象

    @staticmethod
    def update_user(
        db: Session, 
        user_id: int, 
        update_data: dict
    ) -> Optional[User]:
        """更新用户信息（需要外部 commit）"""
        user = UserCRUD.get_user_by_id(db, user_id)
        if not user:
            return None
        
        # 更新字段，排除密码盐值内部字段
        update_data.pop('_temp_salt', None)
        
        for key, value in update_data.items():
            if hasattr(user, key):
                setattr(user, key, value)
        
        db.refresh(user)
        return user

    @staticmethod
    def delete_user(db: Session, user_id: int) -> bool:
        """删除用户（需要外部 commit）"""
        user = UserCRUD.get_user_by_id(db, user_id)
        if not user:
            return False
        
        db.delete(user)
        return True

    @staticmethod
    def hash_and_update_password(
        db: Session, 
        user: User, 
        new_hashed_pwd: str,
        salt: bytes
    ):
        """设置密码哈希和盐值"""
        # 存储格式：salt_hex:hash_hex
        stored_format = f"{salt.hex()}:{new_hashed_pwd}"
        user.password = stored_format
        db.refresh(user)


# ==================== 批量操作 ====================

class BatchUserCRUD:
    """批量数据导入工具"""
    
    @staticmethod
    def create_batch_users(db: Session, users_data: List[dict]) -> tuple[List[User], List[str]]:
        """
        批量创建用户
        
        Returns:
            (成功创建的列表，失败的错误信息列表)
        """
        created = []
        errors = []
        
        for idx, user_data in enumerate(users_data):
            try:
                db_user = UserCRUD.create_user_obj(db, user_data)
                created.append((idx + 1, db_user))
            except Exception as e:
                errors.append(f"用户 {idx+1}: {str(e)}")
        
        return created, errors

    @staticmethod
    def commit_batch(db: Session):
        """批量提交 - 确保原子性"""
        try:
            db.commit()
            # 刷新所有已添加的对象
            for obj in db.new:
                db.refresh(obj)
        except Exception as e:
            db.rollback()
            raise e

    @staticmethod
    def rollback_batch(db: Session, msg=None):
        """批量回滚"""
        db.rollback()
        if msg:
            print(f"批量操作失败：{msg}")
