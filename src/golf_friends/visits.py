from dataclasses import asdict, dataclass
from datetime import date, time
from pathlib import Path
from uuid import uuid4

from golf_friends.config import PLANNED_VISITS_FILE
from golf_friends.repositories import JsonRepository


@dataclass(frozen=True)
class PlannedVisit:
    id: str
    name: str
    visit_date: str
    start_time: str
    end_time: str

    @classmethod
    def create(
        cls,
        name: str,
        visit_date: date,
        start_time: time,
        end_time: time,
    ) -> "PlannedVisit":
        return cls(
            id=str(uuid4()),
            name=name.strip(),
            visit_date=visit_date.isoformat(),
            start_time=start_time.strftime("%H:%M"),
            end_time=end_time.strftime("%H:%M"),
        )

    @classmethod
    def from_dict(cls, data: dict) -> "PlannedVisit":
        return cls(
            id=str(data["id"]),
            name=str(data["name"]),
            visit_date=str(data["visit_date"]),
            start_time=str(data["start_time"]),
            end_time=str(data["end_time"]),
        )

    def to_dict(self) -> dict:
        return asdict(self)


class JsonVisitRepository(JsonRepository[PlannedVisit]):
    def __init__(self, file_path: Path = PLANNED_VISITS_FILE) -> None:
        super().__init__(file_path)

    def from_dict(self, data: dict) -> PlannedVisit:
        return PlannedVisit.from_dict(data)

    def to_dict(self, item: PlannedVisit) -> dict:
        return item.to_dict()


class VisitService:
    def __init__(self, repository: JsonVisitRepository) -> None:
        self.repository = repository

    def list_visits(self) -> list[PlannedVisit]:
        return sorted(
            self.repository.load_all(),
            key=lambda visit: (visit.visit_date, visit.start_time, visit.name.lower()),
        )

    def list_upcoming_visits(self, today: date) -> list[PlannedVisit]:
        return [
            visit
            for visit in self.list_visits()
            if date.fromisoformat(visit.visit_date) >= today
        ]

    def add_visit(
        self,
        name: str,
        visit_date: date,
        start_time: time,
        end_time: time,
    ) -> PlannedVisit:
        clean_name = name.strip()
        if not clean_name:
            raise ValueError("Bitte gib einen Namen ein.")
        if end_time <= start_time:
            raise ValueError("Die Endzeit muss nach der Startzeit liegen.")

        visit = PlannedVisit.create(
            name=clean_name,
            visit_date=visit_date,
            start_time=start_time,
            end_time=end_time,
        )
        visits = self.repository.load_all()
        visits.append(visit)
        self.repository.save_all(visits)
        return visit
