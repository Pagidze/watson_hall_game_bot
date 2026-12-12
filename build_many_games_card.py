from mediatg import build_media_photos
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from domain import Game
    from build_keyboard import KeyboardBuilder
    from aiogram.types import InlineKeyboardButton, InputMediaPhoto


async def build_many_games_card(items:list[Game]| None,
                                keyboard: list[InlineKeyboardButton],
                                page: int,
                                kb: KeyboardBuilder) -> tuple[list[InputMediaPhoto], dict[str, Any]]:

    """TODO: Ошибку доделать"""
    if not items:
        return {'text': 'Лол, ошибка'}

    paths = [game.image for game in items]
    media = build_media_photos(paths)

    text = ''
    count = len(items)

    for c in range(count):
        text += f'{c + 1}. {items[c].title}\n'

    keyboard = kb.many_games(items, keyboard, page)

    return media, {'text': text, 'parse_mode': "HTML", 'reply_markup': keyboard}