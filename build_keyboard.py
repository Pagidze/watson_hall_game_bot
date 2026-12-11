from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from const_text import CB_MENU, BT_MENU, BT_BACK, CB_PAGE_PREFIX, BT_RANDOM, CB_RANDOM_PREFIX, BT_FORWARD, BT_ALL_GAMES, \
    CB_ALL_GAMES, BT_NEXT_GAME, CB_GAME_ID_PREFIX, BT_RULE, BT_VIDEO_RULE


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
        return self.callback(BT_BACK, f'{CB_PAGE_PREFIX}:{page}')

    def build_key_random(self, items: str = '') -> InlineKeyboardButton:
        return self.callback(BT_RANDOM, f'{CB_RANDOM_PREFIX}:{items}')

    def build_key_all_games(self) -> InlineKeyboardButton:
        return self.callback(BT_ALL_GAMES, CB_ALL_GAMES)

    def build_key_forward(self, page: int) -> InlineKeyboardButton:
        return self.callback(BT_FORWARD, f'{CB_PAGE_PREFIX}:{page}')

    def build_key_next_game(self, game_id: int, page: int) -> InlineKeyboardButton:
        return self.callback(BT_NEXT_GAME, f'{CB_GAME_ID_PREFIX}:{game_id} {page}')

class KeyboardBuilder:
    def __init__(self):
        self.btn = ButtonFactory()

    @staticmethod
    def _markup(rows: list[list[InlineKeyboardButton]]) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup(inline_keyboard=rows)

    def main_menu(self) -> InlineKeyboardMarkup:
        return self._markup([[self.btn.build_key_random(), self.btn.build_key_all_games()]])

    def random_row(self, items: str = '') -> list[InlineKeyboardButton]:
        return [self.btn.build_key_random(items), self.btn.build_key_menu()]

    def catalog_row(self, total_count: int, page: int, page_size: int) -> list[InlineKeyboardButton]:

        row = []
        if page > 1:
            row.append(self.btn.build_key_back(page - 1))
        row.append(self.btn.build_key_menu())
        if total_count > page * page_size:
            row.append(self.btn.build_key_forward(page + 1))

        return row

    def build_game_enter_row(self, page: int, game_id: int) -> list[InlineKeyboardButton]:
        return [self.btn.build_key_menu(), self.btn.build_key_back(page), self.btn.build_key_next_game(game_id, page)]

    def game_card(self, rules, video_rules, extension, external_kb):

        create_kb = []

        if rules:
            rules_key = self.btn.url(BT_RULE, rules)

            create_kb.append(rules_key)

        if video_rules:
            video_rules_key = self.btn.url(BT_VIDEO_RULE, video_rules)

            create_kb.append(video_rules_key)

        kb = [create_kb]

        if extension:

            for j in range(0, len(extension['data']), 2):
                kb.append([
                    self.btn.url(extension['data'][i]['title'], extension['data'][i]['url'])
                    for i in range(j, min(j + 2, len(extension['data'])))
                ])

        kb.append(external_kb)

        # Создаем объект инлайн-клавиатуры
        keyboard = self._markup(kb)

        return keyboard

    def many_games(self, items, external_kb, page):

        count = len(items)

        create_kb = [
            [
                self.btn.build_key_number_game(text=str(i + 1), data=f'{CB_GAME_ID_PREFIX}:{items[i]["id"]} {page}')
                for i in range(j, min(j + 3, count))
            ]
            for j in range(0, count, 3)
        ]

        create_kb.append(external_kb)

        # Создаем объект инлайн-клавиатуры
        keyboard = self._markup(create_kb)

        return keyboard

btn = ButtonFactory
kb = KeyboardBuilder