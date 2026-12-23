from fastapi import APIRouter, Depends, Query, HTTPException
from schemas.history import HistoryAddRequest, HistoryNewsListResponse
from models.users import User
from config.db_conf import get_database
from utils.auth import get_current_user
from utils.reponse import success_reponse
from starlette import status
from sqlalchemy.ext.asyncio import AsyncSession
from crud.history import db_add_history, db_get_history_list, db_remove_history, db_clear_history

router = APIRouter(prefix="/api/history", tags=["history"])

@router.post("/add")
async def add_history(
    data: HistoryAddRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_database)
):
    result = await db_add_history(user.id, data.news_id, db)
    return success_reponse(message="添加浏览历史成功", data=result)

@router.get("/list")
async def get_history_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100, alias="pageSize"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_database)
):
    rows, total = await db_get_history_list(page, page_size, user.id, db)
    
    history_list = [{
        **news.__dict__,
        "views_time": views_time,
        "history_id": history_id
    } for news, history_id, views_time in rows]

    has_more = page*page_size < total
    data = HistoryNewsListResponse(list=history_list, total=total, hasMore=has_more)
    return success_reponse(message="获取浏览历史列表成功", data=data)

@router.delete("/delete/{history_id}")
async def remove_history(history_id: int, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_database)):
    result = await db_remove_history(user_id=user.id, news_id=history_id, db=db)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="浏览记录不存在")
    return success_reponse(message="删除浏览记录成功")

@router.delete("/clear")
async def clear_history(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_database)):
    result = await db_clear_history(user_id=user.id, db=db)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="浏览记录不存在")
    return success_reponse(f"清除{result}条浏览记录成功")