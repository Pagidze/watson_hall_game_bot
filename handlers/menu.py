from aiogram import Router, F
from aiogram.types import (Message, CallbackQuery)
from aiogram.filters import Command

from const_text import CB_MENU
from cards import TextMessage
from build_keyboard import KeyboardBuilder

router = Router()

async def show_main_menu(target: Message, kb: KeyboardBuilder) -> None:
    card = TextMessage(text="Меню:\nВыберите действие\n\nЕсли кнопки не работают, введите команду /menu",
                       markup=kb.main_menu())
    await card.send_message(target)

@router.message(Command(CB_MENU))
async def menu_command_handler(message: Message, kb: KeyboardBuilder) -> None:

    await show_main_menu(message, kb)

@router.callback_query(F.data == CB_MENU) # noqa
async def back_to_menu_handler(clb: CallbackQuery, kb: KeyboardBuilder) -> None:

    if isinstance(clb.message, Message):

        await show_main_menu(clb.message, kb)

    else:

        await clb.answer("Сообщение устарело, введите /menu", show_alert=True)