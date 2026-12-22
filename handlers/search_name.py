from aiogram import Router, F
from aiogram.types import (Message, CallbackQuery)
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext


from const_text import CB_MENU, CB_SEARCH_NAME, CB_AGAIN
from cards import TextMessage, CardRenderer
from build_keyboard import KeyboardBuilder
from handlers.menu import show_main_menu
from repository import GameRepository
from settings import Settings


router = Router()

class SearchStates(StatesGroup):
    waiting_title = State()

@router.callback_query(F.data == CB_SEARCH_NAME)
async def ask_name(clb: CallbackQuery, kb: KeyboardBuilder, state: FSMContext):

    card = TextMessage(text='Введите название игры', markup=kb.back_to_menu())
    await card.send_message(clb.message)
    await state.set_state(SearchStates.waiting_title)
    await clb.answer()

@router.callback_query(F.data == CB_MENU)
async def back_to_menu(clb: CallbackQuery, state: FSMContext):

    await state.clear()
    await show_main_menu(clb.message)
    await clb.answer()

@router.message(Command(CB_MENU))
async def menu_command(msg: Message, state: FSMContext):
    await state.clear()
    await show_main_menu(msg)

@router.message(SearchStates.waiting_title, F.text, ~F.text.startswith("/"))
async def name_handler(msg: Message, state: FSMContext, db: GameRepository, settings: Settings, kb: KeyboardBuilder,
                       renderer: CardRenderer,):
    query = msg.text or ""
    games = await db.search_by_title(query, settings.search_threshold)
    await state.clear()
    keyboard = kb.search_by_title_list()
    if len(games) == 0:
        card = TextMessage(text='Игр не найдено.', markup=kb.search_by_title())
        await card.send_message(msg)

    elif len(games) == 1:
        item = renderer.game_card(games[0], keyboard)
        await item.send_message(msg)

    else:
        media, text = renderer.catalog_page(games, keyboard, page=0)

        await media.send_message(msg)
        await text.send_message(msg)

@router.callback_query(F.data == CB_AGAIN)
async def try_again_handler(clb: CallbackQuery, state: FSMContext, kb: KeyboardBuilder,):

    await state.clear()
    await ask_name(clb, kb, state)