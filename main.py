import argparse
from datetime import datetime, timedelta
from pathlib import Path
from calendar_io import LOCAL_TZ, load_person
from models import Interval
from scheduler import common_free, daily_windows

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("files", nargs="+")
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--min-hours", type=float, default=2)
    p.add_argument("--from-hour", type=int, default=9)
    p.add_argument("--to-hour", type=int, default=23)
    return p.parse_args()

def main():
    args = parse_args()
    now = datetime.now(LOCAL_TZ)
    overall = Interval(now, now + timedelta(days=args.days + 1))
    people = [load_person(Path(f).stem, f, overall) for f in args.files]
    min_length = timedelta(hours=args.min_hours)
    found = False
    for window in daily_windows(now, args.days, args.from_hour, args.to_hour):
        for slot in common_free(people, window, min_length):
            found = True
            print(f"{slot.start:%a %b %d}  {slot.start:%H:%M} - {slot.end:%H:%M}  ({slot.duration})")
    if not found:
        print("No common free slots found.")

if __name__ == "__main__":
    main()