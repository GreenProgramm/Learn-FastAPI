from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from datetime import datetime
from sqlalchemy import Index, UniqueConstraint, Integer, ForeignKey, DateTime
from models.users import User
from models.news import News

class Base(DeclarativeBase):
    pass

class History(Base):
    """
    浏览历史ORM
    """
    __tablename__ = "history"

    # 创建索引
    # 唯一约束 当前用户 当前新闻 只能收藏一次
    __table_args__ = (
        UniqueConstraint("user_id", "news_id", name="user_name_unique"),
        Index("fk_favorite_user_idx", "user_id"),
        Index("fk_favorite_news_idx", "news_id")
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="浏览历史ID")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey(User.id), nullable=False, comment="用户ID")
    news_id: Mapped[int] = mapped_column(Integer, ForeignKey(News.id), nullable=False, comment="新闻ID")
    view_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False, comment="浏览时间")

    def __repr__(self):
        return f"<History(id={self.id}, user_id={self.user_id}, news_id={self.news_id}, created_at={self.created_at})>"