from sqlalchemy import select, delete, update, func
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from models.news import News
from models.history import History

async def db_add_history(user_id: int, news_id: int, db: AsyncSession):
    # 查询有没有浏览 有就更新浏览时间 没有就创建
    stmt = select(History).where(History.news_id == news_id, History.user_id == user_id)
    current_time = datetime.now()
    history = await db.execute(stmt)
    if history.scalar_one_or_none() is not None:
        history.view_time = current_time
    else:
        history = History(user_id=user_id, news_id=news_id, view_time=current_time)
        db.add(history)
    await db.commit()
    await db.flush(history)
    return history

async def db_get_history_list(page: int, page_size: int, user_id: int, db: AsyncSession):
    count_query = select(func.count()).where(History.user_id == user_id)
    count_result = await db.execute(count_query)
    count_result = count_result.scalar_one()

    offset = (page - 1)*page_size
    rows_query = (
        select(News, History.id.label("history_id"), History.view_time.label("view_time"))
        .join(History, News.id == History.news_id)
        .where(History.user_id == user_id)
        .order_by(History.view_time)
        .offset(offset).limit(page_size)
    )
    rows = await db.execute(rows_query)
    rows = rows.all()
    return rows, count_result

async def db_remove_history(user_id: int, news_id: int, db: AsyncSession):
    stmt = delete(History).where(History.user_id == user_id, History.news_id == news_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0

async def db_clear_history(user_id: int, db: AsyncSession):
    stmt = delete(History).where(History.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount or 0