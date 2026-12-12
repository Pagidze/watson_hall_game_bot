from collections.abc import Sequence
from pathlib import Path

from aiogram.types import FSInputFile, InputMediaPhoto


class MediaLoader:
    def __init__(self, image_dir: Path) -> None:
        self._image_dir = image_dir

    def photo(self, path: str) -> FSInputFile:
        return FSInputFile(self._image_dir / path)

    def album(self, paths: Sequence[str]) -> list[InputMediaPhoto]:
        return [InputMediaPhoto(media=self.photo(path)) for path in paths]