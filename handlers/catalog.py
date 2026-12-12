from aiogram import Router
from aiogram.types import (Message, CallbackQuery)

from callback import PageCb, GameCb
from repository import GameRepository
from cards import TextMessage, CardRenderer
from build_keyboard import KeyboardBuilder
from settings import Settings

router = Router()

async def show_game_list(message: Message,
                         page:int,
                         db: GameRepository,
                         kb: KeyboardBuilder,
                         renderer: CardRenderer,
                         settings: Settings
                         ) -> None:

    items, total_count = await db.get_game_page_data(page=page, page_size=settings.page_size)
    keyboard = kb.catalog_row(total_count, page, settings.page_size)

    if items:
        media, text = renderer.catalog_page(items, keyboard, page)

        await media.send_message(message)
        await text.send_message(message)

    else:
        await TextMessage(text='Лол, ошибка', markup=kb._markup([keyboard])).send_message(message)

@router.callback_query(PageCb.filter())
async def games_page_handler(clb: CallbackQuery,
                             callback_data: PageCb,
                             db: GameRepository,
                             kb: KeyboardBuilder,
                             renderer: CardRenderer,
                             settings: Settings) -> None:

    if isinstance(clb.message, Message):

        await show_game_list(clb.message, callback_data.page, db, kb, renderer, settings)

    else:

        await clb.answer("Сообщение устарело, введите /menu", show_alert=True)

@router.callback_query(GameCb.filter())
async def games_enter_handler(clb: CallbackQuery,
                              callback_data: GameCb,
                              db: GameRepository,
                              kb: KeyboardBuilder,
                              renderer: CardRenderer) -> None:

    keyboard = kb.build_game_enter_row(callback_data.page, await db.get_next_game_id(current_id=callback_data.id))

    game = await db.get_game_by_id(callback_data.id)
    if not game:
        item = TextMessage(text='Лол, ошибка', markup=kb._markup([keyboard]))
    else:
        item = renderer.game_card(game, keyboard)

    if isinstance(clb.message, Message):

        await item.send_message(clb.message)

    else:

        await clb.answer("Сообщение устарело, введите /menu", show_alert=True)