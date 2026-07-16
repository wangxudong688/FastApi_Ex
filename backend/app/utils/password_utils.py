"""密码工具模块 - 提供安全的密码哈希和验证功能"""

import hashlib
import secrets


def hash_password(password: str, salt: bytes = None) -> tuple[str, bytes]:
    """
    对密码进行哈希处理
    
    Args:
        password: 明文密码
        salt: 盐值，如果为 None 则生成新的随机盐
    
    Returns:
        (哈希后的密码字符串，盐值 bytes)
    """
    if salt is None:
        # 生成 16 字节（32 字符）的随机盐
        salt = secrets.token_bytes(16)
    
    # 使用 SHA-256+Salt 进行哈希
    pwd_hash = hashlib.pbkdf2_hmac(
        'sha256', 
        password.encode('utf-8'), 
        salt, 
        100000  # 迭代次数，增加计算成本
    )
    
    return pwd_hash.hex(), salt


def verify_password(password: str, hashed_pwd: str, salt: bytes) -> bool:
    """
    验证密码是否匹配
    
    Args:
        password: 明文密码
        hashed_pwd: 存储的哈希值（十六进制字符串）
        salt: 盐值 bytes
    
    Returns:
        True 如果匹配，否则 False
    """
    # 重新计算哈希
    new_hash, _ = hash_password(password, salt)
    return secrets.compare_digest(new_hash, hashed_pwd)


def create_password_verification(user_data: dict) -> dict:
    """
    为密码字段创建验证装饰器（可用于 Pydantic 模型）
    
    Returns:
        (新字段值，salt_hex)
    """
    password = user_data.get('password', '')
    if not password or len(password) < 8:
        raise ValueError("密码长度至少需要 8 位")
    
    hashed_pwd, salt = hash_password(password)
    
    # 存储格式：salt(十六进制):hash(十六进制)
    stored_format = f"{salt.hex()}:{hashed_pwd}"
    
    return {
        'password': stored_format,  # 用存储的哈希替换明文密码
        '_temp_salt': salt          # 内部使用，标记盐值
    }


def extract_password_info(stored: str) -> tuple[str, bytes]:
    """
    从存储格式中提取盐值和哈希值
    
    Returns:
        (哈希字符串，盐值 bytes)
    """
    parts = stored.split(':')
    if len(parts) != 2:
        raise ValueError("密码格式错误")
    
    salt_hex, hashed_pwd = parts
    return hashed_pwd, bytes.fromhex(salt_hex)


# 快捷验证函数（从 UserCreate schema）
def verify_password_stored(password: str, stored: str) -> bool:
    """直接使用存储的格式验证密码"""
    try:
        hashed_pwd, salt = extract_password_info(stored)
        return verify_password(password, hashed_pwd, salt)
    except ValueError as e:
        # 如果解析失败，返回 False（不泄露信息）
        # 这里可以记录日志
        return False
