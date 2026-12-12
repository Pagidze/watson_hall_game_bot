from aiogram import Bot, Dispatcher, F
from aiogram.types import (Message, CallbackQuery)
from aiogram.filters import Command

from build_game import build_game_message
from build_many_games_card import build_many_games_card
from sqltotg import GameRepository
from config import PAGE_SIZE, MAX_RANDOM_HISTORY, BOT_TOKEN
from const_text import CB_MENU, CB_PAGE_PREFIX, CB_GAME_ID_PREFIX, CB_ALL_GAMES, CB_RANDOM_PREFIX
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from domain import Game
    from build_keyboard import KeyboardBuilder
    from aiogram.types import InlineKeyboardButton, InputMediaPhoto

bot = Bot(BOT_TOKEN)
dp = Dispatcher()
db = GameRepository()
kb = KeyboardBuilder()


async def show_main_menu(target: Message) -> None:

    await target.answer(
        text="Меню:\nВыберите действие\n\nЕсли кнопки не работают, введите команду /menu",
        reply_markup=kb.main_menu(),
    )

@dp.message(Command(CB_MENU))
async def menu_command_handler(message: Message) -> None:

    await show_main_menu(message)

@dp.callback_query(F.data == CB_MENU)
async def back_to_menu_handler(clb: CallbackQuery) -> None:

    if clb.message is not None:

        await show_main_menu(clb.message)

async def kb_random(items_list) -> tuple[Game|None, list[InlineKeyboardButton]]:

    if len(items_list) == 1:
        id_list = None
        clb_data = ''
    else:
        clb_data = items_list[1]
        id_list = list(map(int, items_list[1].split()))

    game = await db.get_random_game(id_list=id_list)

    if id_list and len(id_list) > MAX_RANDOM_HISTORY:
        clb_data = clb_data[clb_data[1:].find(' ') + 1:]

    clb_data += f' {game["id"]}'

    return game, kb.random_row(clb_data)


@dp.callback_query(F.data.startswith(f'{CB_RANDOM_PREFIX}:'))
async def random_handler(clb: CallbackQuery) -> None:

    game, keyboard = await kb_random(clb.data.split(":", maxsplit=1))

    result = build_game_message(game, keyboard, kb)

    await clb.message.answer_photo(**result)

@dp.callback_query(F.data.in_([CB_ALL_GAMES]))
async def all_games(clb: CallbackQuery) -> None:

    await show_game_list(clb.message, 1)

async def game_list(page, page_size) ->  tuple[list[InputMediaPhoto], dict[str, Any]]:

    items, total_count = await db.get_game_page_data(page=page, page_size=page_size)

    keyboard = kb.catalog_row(total_count, page, page_size)

    media, text = await build_many_games_card(items, keyboard, page, kb)

    return media, text

async def show_game_list(message: Message, page) -> None:

    media, text = await game_list(page, PAGE_SIZE)

    await message.answer_media_group(media=media)
    await message.answer(**text)

@dp.callback_query(F.data.startswith(f"{CB_PAGE_PREFIX}:"))
async def games_page_handler(clb: CallbackQuery) -> None:

    page = int(clb.data.split(":", maxsplit=1)[1])

    await show_game_list(clb.message, page)

@dp.callback_query(F.data.startswith(f"{CB_GAME_ID_PREFIX}:"))
async def games_enter_handler(clb: CallbackQuery) -> None:

    id, page = map(int, (clb.data.split(":", maxsplit=1)[1]).split())

    keyboard = kb.build_game_enter_row(page, await db.get_next_game_id(current_id=id))

    game = await db.get_game_by_id(id)

    result = build_game_message(game[0], keyboard, kb)

    await clb.message.answer_photo(**result)

if __name__ == '__main__':
    dp.run_polling(bot)