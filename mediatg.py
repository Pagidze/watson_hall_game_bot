from aiogram.types import FSInputFile, InputMediaPhoto
from config import PATH_TO_FILE

def upload_photo(path: str) -> FSInputFile:

    return FSInputFile(f"{PATH_TO_FILE}/{path}")

def build_media_photos(paths: list[str]) -> list[InputMediaPhoto]:

    return [InputMediaPhoto(media=upload_photo(path)) for path in paths]