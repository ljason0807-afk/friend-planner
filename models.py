from dataclasses import dataclass, field
from datetime import datetime, timedelta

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

@dataclass(frozen=True)
class Activity:
    name: str
    duration: timedelta
    time_of_day: str
    cost: float
    outdoor: bool