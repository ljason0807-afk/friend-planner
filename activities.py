import json
from datetime import timedelta
from models import Activity, Interval
from weather import is_good

STEP = timedelta(minutes=30)

def load_activities(path):
    with open(path) as f:
        data = json.load(f)
    return [
        Activity(d["name"], timedelta(hours=d["hours"]), d["time_of_day"], d["cost"], d["outdoor"])
        for d in data
    ]

def part_of_day(moment):
    if moment.hour < 12:
        return "morning"
    if moment.hour < 17:
        return "afternoon"
    return "evening"

def earliest_start(activity, slot, forecast=None):
    check_weather = forecast is not None and activity.outdoor
    start = slot.start
    while start + activity.duration <= slot.end:
        right_time = activity.time_of_day == "any" or part_of_day(start) == activity.time_of_day
        if right_time and (not check_weather or is_good(forecast, Interval(start, start + activity.duration))):
            return start
        start += STEP
    return None

def suggest(activities, slot, budget, limit=3, forecast=None):
    options = []
    for activity in activities:
        if activity.cost > budget:
            continue
        start = earliest_start(activity, slot, forecast)
        if start is not None:
            options.append((activity.duration / slot.duration, activity, start))
    options.sort(key=lambda o: o[0], reverse=True)
    return [(activity, start) for _, activity, start in options[:limit]]