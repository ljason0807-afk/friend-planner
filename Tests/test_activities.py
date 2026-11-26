import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from activities import earliest_start, suggest
from models import Activity, Interval

def t(h, m=0):
    return datetime(2026, 11, 25, h, m)

def slot(a, b):
    return Interval(t(a), t(b))

def act(name, hours, time_of_day="any", cost=0, outdoor=False):
    return Activity(name, timedelta(hours=hours), time_of_day, cost, outdoor)

def names(result):
    return [a.name for a, _ in result]

def test_too_long_is_excluded():
    assert suggest([act("movie", 2.5)], slot(9, 10), 50) == []

def test_over_budget_is_excluded():
    assert suggest([act("dinner", 2, cost=30)], slot(18, 22), 20) == []

def test_within_budget_is_included():
    assert names(suggest([act("dinner", 2, cost=30)], slot(18, 22), 30)) == ["dinner"]

def test_evening_activity_not_in_morning_slot():
    assert suggest([act("movie", 2, "evening")], slot(9, 12), 50) == []

def test_evening_activity_in_evening_slot():
    assert names(suggest([act("movie", 2, "evening")], slot(18, 22), 50)) == ["movie"]

def test_earliest_start_waits_for_time_of_day():
    assert earliest_start(act("movie", 2, "evening"), slot(15, 22)) == t(17)

def test_earliest_start_none_when_it_cannot_fit():
    assert earliest_start(act("movie", 2, "evening"), slot(15, 18)) is None

def test_larger_fill_ranks_first():
    activities = [act("coffee", 1), act("hike", 4)]
    assert names(suggest(activities, slot(9, 17), 50)) == ["hike", "coffee"]

def test_limit():
    activities = [act("a", 1), act("b", 2), act("c", 3), act("d", 4)]
    assert len(suggest(activities, slot(9, 17), 50, limit=2)) == 2