from mediatg import upload_photo
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from domain import Game
    from build_keyboard import KeyboardBuilder
    from aiogram.types import InlineKeyboardButton, FSInputFile


def build_game_message(game: Game|None,
                       keyboard: list[InlineKeyboardButton],
                       kb: KeyboardBuilder)  -> dict[str, Any]:

    """TODO: Обработать ошибку"""
    if not game:
        return {'text': 'Лол, ошибка'}

    photo = upload_photo(game.image)

    text = (f"<b>{game.title.upper()}</b>\n" +
            f"<b>Возраст:</b> {game.age}+\n" +
            f"<b>Кол-во игроков:</b> {game.players_text}\n" +
            f"<b>Время:</b> {game.playtime_text}\n" +
            f"<b>Описание:</b> {game.description}\n")

    keyboard = kb.game_card(game.rules, game.video_rules, game.extensions, keyboard)

    return {'photo': photo, 'caption': text, 'parse_mode': "HTML", 'reply_markup': keyboard}