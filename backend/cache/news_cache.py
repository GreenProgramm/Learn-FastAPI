from config.redis_conf import get_json_cache, set_cache
from typing import Any, List, Dict, Optional

CATEGORISE_KEY = "news:categories"
NEWS_LIST_PREFIX = "news_list"

# 获取新闻分类缓存
async def get_cached_categories():
    return await get_json_cache(CATEGORISE_KEY)

# 写入新闻分类缓存：缓存的数据，过期时间
# 分类 配置7200；列表：600；详情：1800； 验证码：120 --数据越稳定，缓存越久
# 分开设置到期时间 防止同时过期 发生雪崩（全部去查数据库）
async def set_cached_categories(data: List[Dict[str, Any]], expire: int = 7200):
    return await set_cache(CATEGORISE_KEY, data, expire)

# 写入新闻缓存 key = news:list:分页id:页码:每页数量 + 列表数据 + 过期时间
async def set_cached_news_list(category_id: Optional[int], page: int, page_size: int, news_list: List[Dict[str, Any]], exipre: int = 1800):
    category_part = category_id if category_id else "all"
    key = f"{NEWS_LIST_PREFIX}:{category_part}:{page}:{page_size}"
    return await set_cache(key, news_list, exipre)

# 获取新闻缓存
async def get_cached_news_list(category_id: Optional[int], page: int, page_size: int):
    category_part = category_id if category_id else "all"
    key = f"{NEWS_LIST_PREFIX}:{category_part}:{page}:{page_size}"
    return await get_json_cache(key)

