from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from config.db_conf import get_database
from schemas.users import UserRequest, UserAuthReponse, UserInfoReponse, UserUpdateRequest, UserChangePasswordRequest
from crud import users
from starlette import status
from utils.reponse import success_reponse
from utils.auth import get_current_user
from models.users import User

router = APIRouter(prefix="/api/user", tags=["user"])

@router.post("/register")
async def register(user_data: UserRequest, db: AsyncSession = Depends(get_database)):
    # 检查用户是否存在 → 注册 → 得到token → 返回
    existing_user = await users.get_user_by_username(user_data.username, db)
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="用户已存在")
    user = await users.create_user(user_data, db)
    token = await users.create_token(user.id, db)
    # return {
    #     "code": 200,
    #     "message": "注册成功",
    #     "data": {
    #         "token": token,
    #         "userInfo": {
    #             "id": user.id,
    #             "username": user.username,
    #             "bio": user.bio,
    #             "avatar": user.avatar
    #         }
    #     }
    # }
    reponse_data = UserAuthReponse(token=token, user_info=UserInfoReponse.model_validate(user))
    return success_reponse(message="注册成功", data=reponse_data)

@router.post("/login")
async def login(user_data: UserRequest, db: AsyncSession = Depends(get_database)):
    # 去数据库检查有无 → 创建token →
    user = await users.authenticate_user(user_data, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在或密码错误")
    token = await users.create_token(user.id, db)
    reponse_data = UserAuthReponse(token=token, user_info=UserInfoReponse.model_validate(user))
    return success_reponse(message="登录成功", data=reponse_data)

@router.get("/info")
async def get_user_info(user: User = Depends(get_current_user)):
    return success_reponse(message="获取用户信息成功", data=UserInfoReponse.model_validate(user))

@router.put("/update")
async def update_user(user_data: UserUpdateRequest, user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_database)):
    user = await users.update_user_info(user_data, user.username, db)
    return success_reponse(message="更新用户成功", data=UserInfoReponse.model_validate(user))

@router.put("/password")
async def change_password(pwd: UserChangePasswordRequest, user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_database)):
    result = await users.change_password(user, pwd.old_password, pwd.new_password, db)
    if not result:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="旧密码错误")
    return success_reponse(message="密码修改成功！")