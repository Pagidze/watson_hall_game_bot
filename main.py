from aiogram import Bot, Dispatcher, F
from aiogram.types import (Message, CallbackQuery)
from aiogram.filters import Command

from sqltotg import GameRepository
from config import PAGE_SIZE, MAX_RANDOM_HISTORY, BOT_TOKEN
from const_text import CB_MENU, CB_PAGE_PREFIX, CB_GAME_ID_PREFIX, CB_ALL_GAMES, CB_RANDOM_PREFIX
from cards import TextMessage, GameCard, CatalogPage, CardRenderer

from domain import Game
from build_keyboard import KeyboardBuilder
from aiogram.types import InlineKeyboardButton

bot = Bot(BOT_TOKEN)
dp = Dispatcher()
db = GameRepository()
kb = KeyboardBuilder()
renderer = CardRenderer(kb)

async def show_main_menu(target: Message) -> None:
    card = TextMessage(text="Меню:\nВыберите действие\n\nЕсли кнопки не работают, введите команду /menu",
                       markup=kb.main_menu())
    await card.send_message(target)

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

    clb_data += f' {game.id}'

    return game, kb.random_row(clb_data)


@dp.callback_query(F.data.startswith(f'{CB_RANDOM_PREFIX}:'))
async def random_handler(clb: CallbackQuery) -> None:

    game, keyboard = await kb_random(clb.data.split(":", maxsplit=1))
    result = renderer.game_card(game, keyboard)

    await result.send_message(clb.message)

@dp.callback_query(F.data.in_([CB_ALL_GAMES]))
async def all_games(clb: CallbackQuery) -> None:

    await show_game_list(clb.message, 1)

async def game_list(page, page_size) ->  tuple[CatalogPage, GameCard]:

    items, total_count = await db.get_game_page_data(page=page, page_size=page_size)
    keyboard = kb.catalog_row(total_count, page, page_size)

    if not items:
        return TextMessage(text='Лол, ошибка', markup=self.kb._markup([nav_row]))

    media, text = await renderer.catalog_page(items, keyboard, page)

    return media, text

async def show_game_list(message: Message, page) -> None:

    items, total_count = await db.get_game_page_data(page=page, page_size=PAGE_SIZE)
    keyboard = kb.catalog_row(total_count, page, PAGE_SIZE)

    if items:
        media, text = renderer.catalog_page(items, keyboard, page)

        await media.send_message(message)
        await text.send_message(message)

    else:
        await TextMessage(text='Лол, ошибка', markup=kb._markup([keyboard])).send_message(message)

@dp.callback_query(F.data.startswith(f"{CB_PAGE_PREFIX}:"))
async def games_page_handler(clb: CallbackQuery) -> None:

    page = int(clb.data.split(":", maxsplit=1)[1])

    await show_game_list(clb.message, page)

@dp.callback_query(F.data.startswith(f"{CB_GAME_ID_PREFIX}:"))
async def games_enter_handler(clb: CallbackQuery) -> None:

    id, page = map(int, (clb.data.split(":", maxsplit=1)[1]).split())

    keyboard = kb.build_game_enter_row(page, await db.get_next_game_id(current_id=id))

    game = await db.get_game_by_id(id)
    item = renderer.game_card(game, keyboard)
    await item.send_message(clb.message)

if __name__ == '__main__':
    dp.run_polling(bot)