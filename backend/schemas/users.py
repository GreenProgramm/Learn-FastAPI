from pydantic import BaseModel
from pydantic import Field, ConfigDict
from typing import Optional

class UserRequest(BaseModel):
    username: str
    password: str

class UserInfoBase(BaseModel):
    """用户信息基础类型"""
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    avatar: Optional[str] = Field(None, max_length=255, description="头像URL")
    gender: Optional[str] = Field(None, max_length=10, description="性别")
    bio: Optional[str] = Field(None, max_length=500, description="个人简介")


class UserInfoReponse(UserInfoBase):
    id: int
    username: str
    # 模型类配置
    model_config = ConfigDict(
        from_attributes=True  # 允许从 ORM 对象中取值
    )


class UserAuthReponse(BaseModel):
    token: str
    user_info: UserInfoReponse = Field(..., alias="userInfo")

    # 模型类配置
    model_config = ConfigDict(
        populate_by_name=True,  # alias 字段名 兼容
        from_attributes=True  # 允许从 ORM 对象中取值
    )

class UserUpdateRequest(BaseModel):
    nickename: str = None
    avatar: str = None
    gender: str = None
    bio: str = None
    phone: str = None

class UserChangePasswordRequest(BaseModel):
    old_password: str = Field(..., alias="oldPassword", description="旧密码")
    new_password: str = Field(..., min_length= 6, alias="newPassword", description="新密码")