from abc import ABC, abstractmethod
import json
from pathlib import Path


class JsonRepository[T](ABC):
    def __init__(self, file_path: Path) -> None:
        self.file_path = file_path

    def load_all(self) -> list[T]:
        if not self.file_path.exists():
            return []

        with self.file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return [self.from_dict(item) for item in data]

    def save_all(self, items: list[T]) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        data = [self.to_dict(item) for item in items]

        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

    @abstractmethod
    def from_dict(self, data: dict) -> T:
        raise NotImplementedError

    @abstractmethod
    def to_dict(self, item: T) -> dict:
        raise NotImplementedError
