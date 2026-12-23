from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from models.news import Category, News
from random import random
from cache.news_cache import get_cached_categories, set_cached_categories, get_cached_news_list, set_cached_news_list
from fastapi.encoders import jsonable_encoder
from schemas.news_base import NewsBase

async def get_categories(db: AsyncSession, skip: int = 0, limit: int = 100):
    # 旁路策略 先查Redis
    cached_categories = await get_cached_categories()
    if cached_categories:
        return cached_categories

    stmt = select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    categories = result.scalars().all()

    # 写入缓存
    if categories:
        categories = jsonable_encoder(categories)
        await set_cached_categories(categories)

    return categories

# 查询指定ID下的新闻
async def get_news_list(db: AsyncSession, category_id: int, skip: int = 0, limit: int = 10):
    # 先查Redis
    page = skip // limit + 1
    news_list = await get_cached_news_list(category_id, page, limit)
    if news_list:
        return [News(**item) for item in news_list]  # 返回 ORM 对象

    stmt = select(News).where(News.category_id == category_id).order_by(News.publish_time.desc()).offset(skip).limit(limit)
    result = await db.execute(stmt)
    news_list = result.scalars().all()

    # 写入缓存
    if news_list:
        # 把 ORM 转换为 dict 才能写入Redis
        # 先把 ORM 转换为 pydantic 再转为 dict
        news_data = [NewsBase.model_validate(item).model_dump(mode="json", by_alias=False) for item in news_list]
        await set_cached_news_list(category_id, page, limit, news_data)
        
    return news_list

# 查询指定ID分类下的新闻数量
async def get_news_count(db: AsyncSession, category_id: int):
    stmt = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stmt)
    return result.scalar_one()  # 只能有一个结果

async def get_news_detail(db: AsyncSession, news_id: int):
    stmt = select(News).where(News.id == news_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def add_news_views(db: AsyncSession, news_id: int):
    stmt = update(News).where(News.id == news_id).values(views = News.views+1)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0

async def get_related_news(db: AsyncSession, news_id: int, news_category_id: int, limit: int = 5):
    # order_by 按照浏览量和发布时间降序取前limit个
    stmt = select(News).where(
        News.id != news_id,
        News.category_id == news_category_id
    ).order_by(
        News.views.desc(),
        News.publish_time.desc()
    ).limit(limit)
    result = await db.execute(stmt)
    related_news = result.scalars().all()
    return [{
        "id": news_detail.id,
        "title": news_detail.title,
        "content": news_detail.content,
        "image": news_detail.image,
        "author": news_detail.author,
        "publishTime": news_detail.publish_time,
        "categoryId": news_detail.category_id,
        "views": news_detail.views,
    } for news_detail in related_news]