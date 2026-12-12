from aiogram import Router
from aiogram.types import (CallbackQuery, InlineKeyboardButton, Message)

from callback import RandomCb
from repository import GameRepository
from cards import TextMessage, CardRenderer
from domain import Game
from build_keyboard import KeyboardBuilder
from settings import Settings

router = Router()

async def kb_random(items_list,
                    db: GameRepository,
                    kb: KeyboardBuilder,
                    settings: Settings) -> tuple[Game|None, list[InlineKeyboardButton]]:

    if items_list == '':
        id_list = None
        clb_data = ''
    else:
        clb_data = items_list
        id_list = list(map(int, clb_data.split()))

    game = await db.get_random_game(id_list=id_list)

    if id_list and len(id_list) > settings.max_random_history:
        clb_data = clb_data[clb_data[1:].find(' ') + 1:]

    clb_data += f' {game.id}'

    return game, kb.random_row(clb_data)


@router.callback_query(RandomCb.filter())
async def random_handler(clb: CallbackQuery,
                         db: GameRepository,
                         callback_data: RandomCb,
                         kb: KeyboardBuilder,
                         renderer: CardRenderer,
                         settings: Settings
                         ) -> None:

    game, keyboard = await kb_random(callback_data.items, db, kb, settings)

    if not game:
        item = TextMessage(text='Лол, ошибка', markup=kb._markup([keyboard]))
    else:
        item = renderer.game_card(game, keyboard)

    if isinstance(clb.message, Message):
        await item.send_message(clb.message)
    else:
        await clb.answer("Сообщение устарело, введите /menu", show_alert=True)