from dataclasses import dataclass, field
from datetime import datetime

@dataclass(frozen=True)
class Interval:
    start: datetime
    end: datetime

    @property
    def duration(self):
        return self.end - self.start

@dataclass
class Person:
    name: str
    busy: list[Interval] = field(default_factory=list)