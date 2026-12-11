from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from config import DATABASE_URL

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
async def get_all_dates(model, session):

    items = await session.execute(select(model))
    result = items.scalars().all()

    return [r.to_dict() for r in result]

@connection
async def get_count_games(model, session):

    total_stmt = select(func.count()).select_from(model)
    return (await session.execute(total_stmt)).scalar_one()

@connection
async def get_random_item(model, session: AsyncSession, id_list=None):

    stmt = select(model)
    if id_list:
        stmt = stmt.where(model.id.notin_(id_list))

    stmt = stmt.order_by(func.random()).limit(1)
    result = await session.execute(stmt)

    return result.scalar_one_or_none().to_dict()

@connection
async def get_next_id(
    model,
    session: AsyncSession,
    current_id: int,):
    # 1. Ищем ближайшую следующую игру после current_id
    stmt = (
        select(model.id)
        .where(model.id > current_id)
        .order_by(model.id.asc())
        .limit(1)
    )
    next_id = (await session.execute(stmt)).scalar_one_or_none()

    if next_id is None:
        first_stmt = select(model.id).order_by(model.id.asc()).limit(1)
        next_id = (await session.execute(first_stmt)).scalar_one_or_none()

    return next_id


@connection
async def get_games_page(model,
                        session: AsyncSession,
                        *,
                        page: int = 1,
                        page_size: int = 6
                        ):

    safe_page = max(1, page)
    offset = (safe_page - 1) * page_size

    total_stmt = select(func.count()).select_from(model)
    total_count = (await session.execute(total_stmt)).scalar_one()

    stmt = (
        select(model)
        .order_by(model.id)
        .offset(offset)
        .limit(page_size)
    )

    result = await session.execute(stmt)

    items = [row.to_dict() for row in result.scalars().all()]

    return items, total_count

@connection
async def get_game(model, session: AsyncSession, game_id):

    stmt = (
        select(model).
        where(model.id == game_id)
    )

    result = await session.execute(stmt)
    items = [row.to_dict() for row in result.scalars().all()]

    return items