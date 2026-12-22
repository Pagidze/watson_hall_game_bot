from domain import Game
from sqlalchemy.ext.asyncio import async_sessionmaker
from sqlalchemy import func, select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from sql.models import Games

def normalize(text: str) -> str:
    return " ".join(text.lower().replace("ё", "е").split())

def escape_like(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
            .replace("%", "\\%")
            .replace("_", "\\_")
    )

class GameRepository:
    def __init__(self, session_maker: async_sessionmaker[AsyncSession]) -> None:
        self._session_maker = session_maker

    async def _get_count_games(self) -> int:
        async with self._session_maker() as session:
            total_stmt = select(func.count()).select_from(Games)
            return (await session.execute(total_stmt)).scalar_one()

    async def _get_all_dates(self) -> list[Games]:
        async with self._session_maker() as session:
            items = await session.execute(select(Games))
            return list(items.scalars().all())

    async def _get_random_item(self, id_list=None) -> Games | None:

        stmt = select(Games)
        if id_list:
            stmt = stmt.where(Games.id.notin_(id_list))

        async with self._session_maker() as session:
            stmt = stmt.order_by(func.random()).limit(1)
            result = await session.execute(stmt)
            return result.scalar_one_or_none()

    async def _get_next_id(
            self,
            current_id: int, ) -> int | None:
        # 1. Ищем ближайшую следующую игру после current_id
        stmt = (
            select(Games.id)
            .where(Games.id > current_id)
            .order_by(Games.id.asc())
            .limit(1)
        )

        async with self._session_maker() as session:

            next_id = (await session.execute(stmt)).scalar_one_or_none()

            if next_id is None:
                first_stmt = select(Games.id).order_by(Games.id.asc()).limit(1)
                next_id = (await session.execute(first_stmt)).scalar_one_or_none()

            return next_id

    async def _get_games_page(self,
                              page: int = 1,
                              page_size: int = 6
                              ) -> list[Games]:

        safe_page = max(1, page)
        offset = (safe_page - 1) * page_size

        stmt = (
            select(Games)
            .order_by(Games.id)
            .offset(offset)
            .limit(page_size)
        )
        async with self._session_maker() as session:
            items = await session.execute(stmt)
            return list(items.scalars().all())

    async def _get_game(self, game_id) -> Games|None:

        stmt = (
            select(Games).
            where(Games.id == game_id)
        )

        async with self._session_maker() as session:
            result = await session.execute(stmt)
            items = result.scalar_one_or_none()

            return items

    async def get_random_game(self, id_list: list[int] | None = None) -> Game|None:
        item = await self._get_random_item(id_list=id_list)
        if item:
            return Game.from_row(item)
        return None

    async def get_game_page_data(self, page: int = 1, page_size: int = 6) -> tuple[list[Game], int]:
        items = await self._get_games_page(page=page, page_size=page_size)
        total_count = await self._get_count_games()
        return [Game.from_row(item) for item in items], total_count

    async def get_next_game_id(self, current_id: int) -> int | None:
        return await self._get_next_id(current_id=current_id)

    async def get_game_by_id(self, game_id: int) -> Game | None:
        items = await self._get_game(game_id=game_id)
        if items:
            return Game.from_row(items)
        return None

    async def search_by_title(self, query: str, threshold: float, limit: int = 6) -> list[Game]:
        q = normalize(query)
        if not q:
            return []

        pattern = f"%{escape_like(q)}%"
        sim = func.greatest(
            func.similarity(func.lower(Games.title), q),
            func.similarity(func.lower(func.coalesce(Games.original_name, "")), q),
        )
        stmt = (
            select(Games)
            .where(or_(sim > threshold, Games.title.ilike(pattern, escape="\\")))
            .order_by(sim.desc())
            .limit(limit)
        )

        async with self._session_maker() as session:
            rows = (await session.execute(stmt)).scalars().all()

        return [Game.from_row(row) for row in rows]