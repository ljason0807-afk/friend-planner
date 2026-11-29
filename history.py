import csv
from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True)
class Record:
    when: datetime
    person: str
    attended: bool

def load_history(path):
    records = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            when = datetime.strptime(row["date"], "%Y-%m-%d").replace(hour=int(row["hour"]))
            records.append(Record(when, row["person"].strip().lower(), row["attended"].strip() == "1"))
    return records