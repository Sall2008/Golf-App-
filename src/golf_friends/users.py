from dataclasses import asdict, dataclass
from uuid import uuid4


@dataclass(frozen=True)
class User:
    id: str
    display_name: str

    @classmethod
    def create(cls, display_name: str) -> "User":
        return cls(id=str(uuid4()), display_name=display_name.strip())

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(
            id=str(data["id"]),
            display_name=str(data["display_name"]),
        )

    def to_dict(self) -> dict:
        return asdict(self)
