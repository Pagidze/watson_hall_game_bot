from mediatg import upload_photo

def build_game_message(game, keyboard, kb):

    photo = upload_photo(game['image'])

    players = f'{game['min_players']} - {game['max_players']}' if game['max_players'] else f'{game['min_players']}+'
    times = f'{game['playtime_min']} - {game['playtime_max']}' if game['playtime_max'] else f'{game['playtime_min']}+'

    text = (f"<b>{game['title'].upper()}</b>\n" +
            f"<b>Возраст:</b> {game['age']}+\n" +
            f"<b>Кол-во игроков:</b> {players}\n" +
            f"<b>Время:</b> {times}\n" +
            f"<b>Описание:</b> {game['description']}\n")

    keyboard = kb.game_card(game['rules'], game['video_rules'], game['extension'], keyboard)

    return {'photo': photo, 'caption': text, 'parse_mode': "HTML", 'reply_markup': keyboard}