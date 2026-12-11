from sql.models import Games
from sql.sgl import get_game, get_games_page, get_next_id, get_random_item


class GameRepository:

    def __init__(self, model=Games) -> None:
        self.model = model

    async def get_random_game(self, id_list: list[int] | None = None) -> dict | None:
        return await get_random_item(self.model, id_list=id_list)

    async def get_game_page_data(self, page: int = 1, page_size: int = 6) -> tuple[list[dict], int]:
        return await get_games_page(self.model, page=page, page_size=page_size)

    async def get_next_game_id(self, current_id: int) -> int | None:
        return await get_next_id(self.model, current_id=current_id)

    async def get_game_by_id(self, game_id: int) -> dict | None:
        return await get_game(self.model, game_id=game_id)