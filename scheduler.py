from models import Interval
from datetime import timedelta

def merge(intervals):
    merged = []
    for iv in sorted(intervals, key=lambda i: i.start):
        if merged and iv.start <= merged[-1].end:
            merged[-1] = Interval(merged[-1].start, max(merged[-1].end, iv.end))
        else:
            merged.append(iv)
    return merged

def common_free(people, window, min_length):
    busy = merge([b for p in people for b in p.busy])
    free, cursor = [], window.start
    for b in busy:
        if b.start > cursor:
            free.append(Interval(cursor, min(b.start, window.end)))
        cursor = max(cursor, b.end)
    if cursor < window.end:
        free.append(Interval(cursor, window.end))
    return [f for f in free if f.duration >= min_length]

def daily_windows(start, days, from_hour, to_hour):
    midnight = start.replace(hour=0, minute=0, second=0, microsecond=0)
    windows = []
    for d in range(days):
        day = midnight + timedelta(days=d)
        windows.append(Interval(day.replace(hour=from_hour), day.replace(hour=to_hour)))
    return windows