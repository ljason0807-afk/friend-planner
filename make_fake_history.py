import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path
from activities import part_of_day

PEOPLE = {
    "alex": lambda weekday, part: 0.15 if weekday < 5 and part == "morning" else 0.85,
    "sam": lambda weekday, part: 0.9 if part == "evening" else 0.3,
    "jordan": lambda weekday, part: 0.9 if weekday >= 5 else 0.4,
    "taylor": lambda weekday, part: 0.05,
}

def main():
    random.seed(7)
    first = date.today() - timedelta(days=300)
    rows = []
    for _ in range(150):
        day = first + timedelta(days=random.randrange(300))
        hour = random.choice([10, 14, 19])
        when = datetime(day.year, day.month, day.day, hour)
        for name, rate in PEOPLE.items():
            p = rate(when.weekday(), part_of_day(when))
            rows.append((day.isoformat(), hour, name, int(random.random() < p)))
    rows.sort()
    path = Path(__file__).resolve().parent / "data" / "history.csv"
    path.parent.mkdir(exist_ok=True)
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "hour", "person", "attended"])
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {path}")

if __name__ == "__main__":
    main()