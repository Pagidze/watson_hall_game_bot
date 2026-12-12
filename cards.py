from dataclasses import dataclass

from aiogram.types import (Message, InlineKeyboardMarkup, FSInputFile)
from aiogram.types import InputMediaPhoto

from build_keyboard import KeyboardBuilder
from domain import Game
from aiogram import Bot, Dispatcher, F
from aiogram.types import (Message, CallbackQuery)
from aiogram.filters import Command

from build_game import build_game_message
from build_many_games_card import build_many_games_card
from mediatg import upload_photo, build_media_photos
from sqltotg import GameRepository
from config import PAGE_SIZE, MAX_RANDOM_HISTORY, BOT_TOKEN
from const_text import CB_MENU, CB_PAGE_PREFIX, CB_GAME_ID_PREFIX, CB_ALL_GAMES, CB_RANDOM_PREFIX
from typing import TYPE_CHECKING, Any

from domain import Game
from build_keyboard import KeyboardBuilder
from aiogram.types import InlineKeyboardButton, InputMediaPhoto


@dataclass(frozen=True, slots=True)
class TextMessage:
    text: str
    markup: InlineKeyboardMarkup

    @classmethod
    def render(cls, item: dict):
        return cls(
            text=item['text'],
            markup=item['reply_markup']
        )

    async def send_message(self, target: Message) -> None:
         await target.answer(text=self.text, reply_markup=self.markup, parse_mode="HTML")

@dataclass(frozen=True, slots=True)
class GameCard:
    caption: str
    photo: FSInputFile
    markup: InlineKeyboardMarkup

    @classmethod
    def render(cls, items: dict):
        return cls(
            caption=items['caption'],
            photo=items['photo'],
            markup=items['reply_markup']
        )

    async def send_message(self, target: Message) -> None:
         await target.answer_photo(caption=self.caption,
                                   photo=self.photo,
                                   reply_markup=self.markup,
                                   parse_mode="HTML")

@dataclass(frozen=True, slots=True)
class CatalogPage:
    media: list[InputMediaPhoto]

    @classmethod
    def render(cls, media: list[InputMediaPhoto]):
        return cls(
            media=media,
        )

    async def send_message(self, target: Message) -> None:

        if len(self.media) == 1:
            await self.send_message_one_photo(target)

        else:
            await target.answer_media_group(media=self.media)

    async def send_message_one_photo(self, target: Message) -> None:
        await target.answer_photo(caption='',
                                  photo=self.media[0].media)


class CardRenderer:

    def __init__(self, kb:  KeyboardBuilder):
        self.kb = kb

    def game_card(self, game: Game|None, nav_row: list[InlineKeyboardButton]) -> GameCard|TextMessage:

        """TODO: Убрать проверку отсюда"""
        if not game:
            return TextMessage(text='Лол, ошибка', markup=self.kb._markup([nav_row]))

        photo = upload_photo(game.image)

        caption = self._format_caption(game)

        keyboard = self.kb.game_card(game.rules, game.video_rules, game.extensions, nav_row)

        return GameCard(caption=caption, photo=photo, markup=keyboard)

    def catalog_page(self, games: list[Game],
                     nav_row: list[InlineKeyboardButton],
                     page: int) -> tuple[CatalogPage, TextMessage]:

        media = self._render_media(games)
        text = self._format_caption_media(games)
        keyboard = self.kb.many_games(games, nav_row, page)

        return CatalogPage(media=media), TextMessage(text=text, markup=keyboard)

    @staticmethod
    def _format_caption(game:Game) -> str:
        lines = [f"<b>{game.title.upper()}</b>",
                   f"<b>Возраст:</b> {game.age}+",
                   f"<b>Кол-во игроков:</b> {game.players_text}",
                   f"<b>Время:</b> {game.playtime_text}",
                   f"<b>Описание:</b> {game.description}"]

        return "\n".join(lines)

    @staticmethod
    def _format_caption_media(games: list[Game]) -> str:
        text = ''
        count = len(games)

        for c in range(count):
            text += f'{c + 1}. {games[c].title}\n'

        return text

    @staticmethod
    def _render_media(games) -> list[InputMediaPhoto]:
        paths = [game.image for game in games]
        return build_media_photos(paths)

