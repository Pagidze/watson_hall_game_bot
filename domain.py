from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sql.models import Games

@dataclass(frozen=True, slots=True)
class Extension:
    title: str
    url: str

@dataclass(frozen=True, slots=True)
class Game:
    id: int
    title: str
    original_name: str
    age: int
    min_players: int
    max_players: int
    playtime_min: int
    playtime_max: int
    image: str
    description: str
    rules: str
    video_rules: str
    is_available: bool
    borrowed_by: str
    extensions: tuple[Extension]

    @classmethod
    def from_row(cls, row: "Games"):
        raw = (row.extensions or {}).get("data", [])
        return cls(
            id=row.id,
            title=row.title,
            age=row.age,
            original_name=row.original_name,
            min_players=row.min_players,
            max_players=row.max_players,
            playtime_min=row.playtime_min,
            playtime_max=row.playtime_max,
            image=row.image,
            description=row.description,
            rules=row.rules,
            video_rules=row.video_rules,
            is_available=row.is_available,
            borrowed_by=row.borrowed_by,
            extensions=tuple(Extension(title=e["title"], url=e["url"]) for e in raw),
        )

    @property
    def players_text(self) -> str:
        return f'{self.min_players} - {self.max_players}' if self.max_players else f'{self.min_players}+'

    @property
    def playtime_text(self) -> str:
        return f'{self.playtime_min} - {self.playtime_max}' if self.playtime_max else f'{self.playtime_min}+'
