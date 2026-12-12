from const_text import CB_PAGE_PREFIX, CB_GAME_ID_PREFIX, CB_RANDOM_PREFIX
from aiogram.filters.callback_data import CallbackData

class PageCb(CallbackData, prefix=CB_PAGE_PREFIX):
    page: int

class GameCb(CallbackData, prefix=CB_GAME_ID_PREFIX):
    id: int
    page: int

class RandomCb(CallbackData, prefix=CB_RANDOM_PREFIX):
    items: str