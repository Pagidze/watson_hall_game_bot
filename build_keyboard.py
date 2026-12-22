from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from const_text import CB_MENU, BT_MENU, BT_BACK, BT_RANDOM, BT_FORWARD, BT_ALL_GAMES, BT_NEXT_GAME, BT_RULE, \
    BT_VIDEO_RULE, BT_SEARCH_NAME, CB_SEARCH_NAME, BT_SEARCH_FILTER, CB_SEARCH_FILTER, BT_AGAIN, CB_AGAIN
from domain import Extension
from callback import PageCb, RandomCb, GameCb


class ButtonFactory:

    @staticmethod
    def callback(text, data) -> InlineKeyboardButton:
        return InlineKeyboardButton(text=text, callback_data=data)

    @staticmethod
    def url(text: str, url: str) -> InlineKeyboardButton:
        return InlineKeyboardButton(text=text, url=url)

    def build_key_number_game(self, text: str, data: str) -> InlineKeyboardButton:
        return self.callback(text, data)

    def build_key_menu(self) -> InlineKeyboardButton:
        return self.callback(BT_MENU, CB_MENU)

    def build_key_back(self, page: int) -> InlineKeyboardButton:
        return self.callback(BT_BACK, PageCb(page=page).pack())

    def build_key_random(self, items: str = '') -> InlineKeyboardButton:
        return self.callback(BT_RANDOM, RandomCb(items=items).pack())

    def build_key_all_games(self) -> InlineKeyboardButton:
        return self.callback(BT_ALL_GAMES, PageCb(page=1).pack())

    def search_name(self) -> InlineKeyboardButton:
        return self.callback(BT_SEARCH_NAME, CB_SEARCH_NAME)

    def build_key_again(self) -> InlineKeyboardButton:
        return self.callback(BT_AGAIN, CB_AGAIN)

    def search_filter(self) -> InlineKeyboardButton:
        return self.callback(BT_SEARCH_FILTER, CB_SEARCH_FILTER)

    def build_key_forward(self, page: int) -> InlineKeyboardButton:
        return self.callback(BT_FORWARD, PageCb(page=page).pack())

    def build_key_next_game(self, game_id: int, page: int) -> InlineKeyboardButton:
        return self.callback(BT_NEXT_GAME, GameCb(page=page, id=game_id).pack())

class KeyboardBuilder:
    def __init__(self):
        self.btn = ButtonFactory()

    @staticmethod
    def _markup(rows: list[list[InlineKeyboardButton]]) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup(inline_keyboard=rows)

    def main_menu(self) -> InlineKeyboardMarkup:
        return self._markup([[self.btn.build_key_random(), self.btn.build_key_all_games()],
                             [self.btn.search_name(), self.btn.search_filter()]
                             ])

    def random_row(self, items: str = '') -> list[InlineKeyboardButton]:
        return [self.btn.build_key_random(items), self.btn.build_key_menu()]

    def back_to_menu(self) -> InlineKeyboardMarkup:
        return self._markup([[self.btn.build_key_menu()]])

    def search_by_title(self) -> InlineKeyboardMarkup:
        return self._markup([[self.btn.build_key_menu(), self.btn.build_key_again()]])

    def search_by_title_list(self) -> list[InlineKeyboardButton]:
        return [self.btn.build_key_menu(), self.btn.build_key_again()]

    def catalog_row(self, total_count: int, page: int, page_size: int) -> list[InlineKeyboardButton]:

        row = []
        if page == 0:
            row.append(self.btn.build_key_menu())
            row.append(self.btn.build_key_again())

            return row

        if page > 1:
            row.append(self.btn.build_key_back(page - 1))
        row.append(self.btn.build_key_menu())
        if total_count > page * page_size:
            row.append(self.btn.build_key_forward(page + 1))

        return row

    def build_game_enter_row(self, page: int, game_id: int|None) -> list[InlineKeyboardButton]:

        if page == 0:
            return [self.btn.build_key_menu(), self.btn.build_key_again()]
        if game_id:
            return [self.btn.build_key_menu(), self.btn.build_key_back(page), self.btn.build_key_next_game(game_id, page)]
        else:
            return [self.btn.build_key_menu(), self.btn.build_key_back(page)]

    def game_card(self, rules: str, video_rules: str, extensions: tuple[Extension], external_kb) -> InlineKeyboardMarkup:

        create_kb = InlineKeyboardBuilder()

        if rules:
            rules_key = self.btn.url(BT_RULE, rules)
            create_kb.add(rules_key)

        if video_rules:
            video_rules_key = self.btn.url(BT_VIDEO_RULE, video_rules)
            create_kb.add(video_rules_key)

        if extensions:

            for extension in extensions:
                create_kb.add(self.btn.url(extension.title, extension.url))

        create_kb.adjust(2)
        create_kb.row(*external_kb)
        keyboard = create_kb.as_markup()

        return keyboard

    def many_games(self, games, external_kb, page: int) -> InlineKeyboardMarkup:

        create_kb = InlineKeyboardBuilder()
        for index, value in enumerate(games):
            create_kb.add(self.btn.callback(text=str(index + 1), data=GameCb(page=page, id=value.id).pack()))

        create_kb.adjust(3)
        create_kb.row(*external_kb)

        keyboard = create_kb.as_markup()

        return keyboard