from pydantic import BaseModel, Field, ConfigDict
from schemas.news_base import NewsBase
from datetime import datetime

class HistoryAddRequest(BaseModel):
    news_id: int = Field(..., alias="newsId")

class HistoryNewsItemResponse(NewsBase):
    history_id: int = Field(alias="historyId")
    views_time: datetime = Field(alias="viewsTime")

class HistoryNewsListResponse(BaseModel):
    list: list[HistoryNewsItemResponse]
    total: int
    has_more: bool = Field(alias="hasMore")

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True
    )

