import argparse
from datetime import datetime, timedelta
from pathlib import Path
from activities import load_activities, suggest
from calendar_io import LOCAL_TZ, load_person
from history import load_history
from models import Interval
from recommender import AttendanceModel, best_start, rank
from scheduler import common_free, daily_windows
from weather import fetch_forecast, summarize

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
    p.add_argument("--lat", type=float)
    p.add_argument("--lon", type=float)
    p.add_argument("--history")
    p.add_argument("--top", type=int, default=3)
    return p.parse_args()

def describe(activity, start):
    cost = "free" if activity.cost == 0 else f"${activity.cost:g}"
    return f"{activity.name} at {start:%H:%M} ({activity.duration}, {cost})"

def weather_line(forecast, slot):
    summary = summarize(forecast, slot) if forecast else None
    if summary is None:
        return None
    rain, temp = summary
    return f"{rain:.0f}% rain, {temp:.0f}°F"

def pick_line(pick, count):
    return f"{pick.expected:.1f}/{count} expected, {pick.everyone:.0%} chance everyone comes"

def main():
    args = parse_args()
    now = datetime.now(LOCAL_TZ)
    overall = Interval(now, now + timedelta(days=args.days + 1))
    people = [load_person(Path(f).stem, f, overall) for f in args.files]
    activities = load_activities(args.activities)
    min_length = timedelta(hours=args.min_hours)
    model = AttendanceModel(load_history(args.history)) if args.history else None
    forecast = None
    if args.lat is not None and args.lon is not None:
        forecast = fetch_forecast(args.lat, args.lon, args.days + 1)
        if forecast is None:
            print("Weather unavailable, continuing without it.")
    found = False
    picks = []
    for window in daily_windows(now, args.days, args.from_hour, args.to_hour):
        for slot in common_free(people, window, min_length):
            found = True
            print(f"{slot.start:%a %b %d}  {slot.start:%H:%M} - {slot.end:%H:%M}  ({slot.duration})")
            line = weather_line(forecast, slot)
            if line:
                print(f"    weather: {line}")
            if model:
                pick = best_start(model, people, slot, min_length)
                if pick:
                    picks.append(pick)
                    print(f"    best start: {pick.start:%H:%M} ({pick_line(pick, len(people))})")
            for activity, start in suggest(activities, slot, args.budget, args.suggestions, forecast):
                print(f"    - {describe(activity, start)}")
    if not found:
        print("No common free slots found.")
    elif picks:
        print("\nTop picks")
        for pick in rank(picks)[:args.top]:
            print(f"  {pick.start:%a %b %d %H:%M}  ({pick_line(pick, len(people))})")

if __name__ == "__main__":
    main()