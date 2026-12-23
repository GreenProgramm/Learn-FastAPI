from models.favorite import Favorite
from models.news import News
from sqlalchemy import select, delete, func
from sqlalchemy.ext.asyncio import AsyncSession

async def is_news_favorite(
        user_id: int,
        news_id: int,
        db: AsyncSession
):
    query = select(Favorite).where(Favorite.user_id==user_id, Favorite.news_id==news_id)
    result = await db.execute(query)
    return result.scalar_one_or_none() is not None

async def add_news_favorite(user_id: int, news_id: int, db: AsyncSession):
    favorite = Favorite(news_id=news_id, user_id=user_id)
    db.add(favorite)
    await db.commit()
    await db.flush(favorite)
    return favorite

async def remove_news_favorite(user_id: int, news_id: int, db: AsyncSession):
    stmt = delete(Favorite).where(Favorite.user_id == user_id, Favorite.news_id == news_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0

async def get_favorite_news(page: int, page_size: int, user_id: str, db: AsyncSession):

    count_query = select(func.count()).where(Favorite.user_id == user_id)
    count_result = await db.execute(count_query)
    total = count_result.scalar_one()

    offset = (page - 1)* page_size
    query = (select(News, Favorite.created_at.label("favorite_time"), Favorite.id.label("favorite_id"))
            .join(Favorite, News.id == Favorite.news_id )
            .where(Favorite.user_id == user_id)
            .order_by(Favorite.created_at.desc())
            .offset(offset).limit(page_size)
            )
    result = await db.execute(query)
    result = result.all()

    return result, total

async def remove_favorites_by_user(user_id: str, db: AsyncSession):
    stmt = delete(Favorite).where(Favorite.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount or 0