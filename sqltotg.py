from sql.models import Games
from sql.sgl import get_game, get_games_page, get_next_id, get_random_item, get_count_games
from domain import Game

class GameRepository:

    def __init__(self, model=Games) -> None:
        self.model = model

    async def get_random_game(self, id_list: list[int] | None = None) -> Game|None:
        item = await get_random_item(id_list=id_list)
        if item:
            return Game.from_row(item)
        return None

    async def get_game_page_data(self, page: int = 1, page_size: int = 6) -> tuple[list[Game]|None, int]:
        items = await get_games_page(page=page, page_size=page_size)
        total_count = await get_count_games(self.model)
        if items:
            return [Game.from_row(item) for item in items], total_count
        return None, total_count

    async def get_next_game_id(self, current_id: int) -> int | None:
        return await get_next_id(current_id=current_id)

    async def get_game_by_id(self, game_id: int) -> list[Game] | None:
        items = await get_game(game_id=game_id)
        if items:
            return [Game.from_row(item) for item in items]
        return None