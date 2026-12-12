from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from config import DATABASE_URL
from sql.models import Games

DB_URL = DATABASE_URL
engine = create_async_engine(url=DATABASE_URL)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)

def connection(method):
    async def wrapper(*args, **kwargs):
        async with async_session_maker() as session:
            try:
                return await method(*args, session=session, **kwargs)
            except Exception as e:
                await session.rollback()
                raise

    return wrapper

@connection
async def get_all_dates(session) -> list[Games]:

    items = await session.execute(select(Games))

    return items.scalars().all()

@connection
async def get_count_games(session) -> int:

    total_stmt = select(func.count()).select_from(Games)
    return (await session.execute(total_stmt)).scalar_one()

@connection
async def get_random_item(session: AsyncSession, id_list=None) -> Games|None:

    stmt = select(Games)
    if id_list:
        stmt = stmt.where(Games.id.notin_(id_list))

    stmt = stmt.order_by(func.random()).limit(1)
    result = await session.execute(stmt)

    return result.scalar_one_or_none()

@connection
async def get_next_id(
    session: AsyncSession,
    current_id: int,) -> int|None:
    # 1. Ищем ближайшую следующую игру после current_id
    stmt = (
        select(Games.id)
        .where(Games.id > current_id)
        .order_by(Games.id.asc())
        .limit(1)
    )
    next_id = (await session.execute(stmt)).scalar_one_or_none()

    if next_id is None:
        first_stmt = select(Games.id).order_by(Games.id.asc()).limit(1)
        next_id = (await session.execute(first_stmt)).scalar_one_or_none()

    return next_id


@connection
async def get_games_page(session: AsyncSession,
                        *,
                        page: int = 1,
                        page_size: int = 6
                        ) -> list[Games]|None:

    safe_page = max(1, page)
    offset = (safe_page - 1) * page_size

    stmt = (
        select(Games)
        .order_by(Games.id)
        .offset(offset)
        .limit(page_size)
    )

    items = await session.execute(stmt)

    return list(items.scalars().all())

@connection
async def get_game (session: AsyncSession, game_id) -> list[Games]:

    stmt = (
        select(Games).
        where(Games.id == game_id)
    )

    result = await session.execute(stmt)
    items = [row for row in result.scalars().all()]

    return items