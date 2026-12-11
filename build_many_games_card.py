from mediatg import build_media_photos


async def build_many_games_card(items, keyboard, page, kb):

    paths = [game["image"] for game in items if game.get("image")]
    media = build_media_photos(paths)

    text = ''
    count = len(items)

    for c in range(count):
        text += f'{c + 1}. {items[c]["title"]}\n'

    keyboard = kb.many_games(items, keyboard, page)

    return media, {'text': text, 'parse_mode': "HTML", 'reply_markup': keyboard}