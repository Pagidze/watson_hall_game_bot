from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import  Column, BigInteger, Text, SmallInteger, Boolean, ForeignKey, JSON
from sqlalchemy.orm import class_mapper

class Base(DeclarativeBase):

    def to_dict(self) -> dict:
        """Универсальный метод для конвертации объекта SQLAlchemy в словарь"""
        # Получаем маппер для текущей модели
        columns = class_mapper(self.__class__).columns
        # Возвращаем словарь всех колонок и их значений
        return {column.key: getattr(self, column.key) for column in columns}

class Users(Base):
    __tablename__ = "Users"

    user_id = Column(BigInteger, primary_key=True, nullable=False)
    tg_id = Column(BigInteger, nullable=False, unique=True)
    tg_chat_id = Column(BigInteger, nullable=False)

class Games(Base):
    __tablename__ = "Games"

    id = Column(BigInteger, primary_key=True, nullable=False)
    title = Column(Text, nullable=False)
    original_name = Column(Text)
    age = Column(SmallInteger, nullable=False)
    min_players = Column(SmallInteger, nullable=False)
    max_players = Column(SmallInteger)
    playtime_min = Column(SmallInteger, nullable=False)
    playtime_max = Column(SmallInteger)
    image = Column(Text, nullable=False)
    description = Column(Text, nullable=False)
    rules = Column(Text)
    video_rules = Column(Text)
    is_available = Column(Boolean, default=True)
    borrowed_by = Column(BigInteger, ForeignKey("Users.user_id"))
    extensions = Column(JSON, nullable=False, server_default="{}")

