from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from repository import GameRepository
from cards import CardRenderer
from build_keyboard import KeyboardBuilder
from handlers import catalog, menu, random_game, search_name
from settings import Settings
from mediatg import MediaLoader
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

settings = Settings()

engine = create_async_engine(url=settings.database_url)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)

bot = Bot(settings.bot_token.get_secret_value(), default=DefaultBotProperties(parse_mode=ParseMode.HTML))
db = GameRepository(async_session_maker)
kb = KeyboardBuilder()
media = MediaLoader(settings.image_dir)
renderer = CardRenderer(kb, media)
dp = Dispatcher(db=db, kb=kb, renderer=renderer, settings=settings)

dp.include_routers(menu.router, random_game.router, catalog.router, search_name.router)

if __name__ == '__main__':
    dp.run_polling(bot)