import argparse
from datetime import datetime, timedelta
from pathlib import Path
from activities import load_activities, suggest
from calendar_io import LOCAL_TZ, load_person
from models import Interval
from scheduler import common_free, daily_windows

DEFAULT_ACTIVITIES = Path(__file__).resolve().parent / "activities.json"

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("files", nargs="+")
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--min-hours", type=float, default=2)
    p.add_argument("--from-hour", type=int, default=9)
    p.add_argument("--to-hour", type=int, default=23)
    p.add_argument("--budget", type=float, default=50)
    p.add_argument("--suggestions", type=int, default=3)
    p.add_argument("--activities", default=str(DEFAULT_ACTIVITIES))
    return p.parse_args()

def describe(activity, start):
    cost = "free" if activity.cost == 0 else f"${activity.cost:g}"
    return f"{activity.name} at {start:%H:%M} ({activity.duration}, {cost})"

def main():
    args = parse_args()
    now = datetime.now(LOCAL_TZ)
    overall = Interval(now, now + timedelta(days=args.days + 1))
    people = [load_person(Path(f).stem, f, overall) for f in args.files]
    activities = load_activities(args.activities)
    min_length = timedelta(hours=args.min_hours)
    found = False
    for window in daily_windows(now, args.days, args.from_hour, args.to_hour):
        for slot in common_free(people, window, min_length):
            found = True
            print(f"{slot.start:%a %b %d}  {slot.start:%H:%M} - {slot.end:%H:%M}  ({slot.duration})")
            for activity, start in suggest(activities, slot, args.budget, args.suggestions):
                print(f"    - {describe(activity, start)}")
    if not found:
        print("No common free slots found.")

if __name__ == "__main__":
    main()