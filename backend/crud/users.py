from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from schemas.users import UserRequest, UserUpdateRequest
from models.users import User, UserToken
from utils import security
import uuid
from datetime import datetime, timedelta
from fastapi import HTTPException

async def get_user_by_username(user_name: str, db: AsyncSession):
    stmt = select(User).where(User.username == user_name)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def create_user(user_data: UserRequest, db: AsyncSession):
    # 先密码加密 再写入数据库
    hashed_password = security.get_hash_password(user_data.password)
    user = User(username=user_data.username, password=hashed_password)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

async def create_token(user_id: int, db: AsyncSession):
    token = str(uuid.uuid4())
    expired_time = datetime.now() + timedelta(days=7)
    query = select(UserToken).where(UserToken.user_id == user_id)
    reuslt = await db.execute(query)
    user_token = reuslt.scalar_one_or_none()
    if user_token:
        user_token.token = token
        user_token.expires_at = expired_time
    else:
        user_token = UserToken(user_id=user_id, token=token, expires_at=expired_time)
        db.add(user_token)
        
    await db.commit()
    return token

async def authenticate_user(user_data: UserRequest, db: AsyncSession):
    user = await get_user_by_username(user_data.username, db)
    if not user:
        return None
    if not security.verify_hash_password(user_data.password, user.password):  # user_data.password 明文 user.passwrod密文
        return None 
    return user

# 根据 Token 查询用户：验证 Token → 查询用户
async def get_user_by_token(token: str, db: AsyncSession):
    query = select(UserToken).where(UserToken.token == token)
    result = await db.execute(query)
    db_token = result.scalar_one_or_none()

    if not db_token or db_token.expires_at < datetime.now():
        return None
    
    user = select(User).where(User.id == db_token.user_id)
    result = await db.execute(user)
    return result.scalar_one_or_none()

# 更新用户信息: update信息 → 检查是否更新 → 返回更新后的用户
async def update_user_info(user_data: UserUpdateRequest, username: str, db: AsyncSession):
    query = update(User).where(User.username == username).values(**user_data.model_dump(
        exclude_unset=True, 
        exclude_none=True
    ))
    result = await db.execute(query)
    await db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    updated_user = await get_user_by_username(username, db)
    return updated_user

async def change_password(user: User, old_password: str, new_password: str, db: AsyncSession):
    if not security.verify_hash_password(old_password, user.password):
        return False
    
    hashed_pwd = security.get_hash_password(new_password)
    user.password = hashed_pwd
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return True