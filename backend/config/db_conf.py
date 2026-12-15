from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

# 1. 创建异步引擎
ASYNC_DATABASE_URL = "postgresql+psycopg://postgres:zym0706..@localhost:5432/postgres"
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=True,
    pool_size=10,
    max_overflow=20
)

AsyncSessionLoacl = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def get_database():
    async with AsyncSessionLoacl() as session:
        try:
            yield session  # 返回数据库会话给路由处理函数
            await session.commit()  # 提交事务
        except Exception as e:
            await session.rollback()  # 有异常 回滚
            raise
        finally:
            await session.close()  # 关闭会话