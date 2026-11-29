import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from history import Record, load_history
from models import Interval, Person
from recommender import AttendanceModel, best_start, rank, score

FIRST_WEDNESDAY = datetime(2026, 1, 7)

def evening(week):
    return (FIRST_WEDNESDAY + timedelta(weeks=week)).replace(hour=19)

def weekday_slot(a, b):
    return Interval(datetime(2026, 11, 25, a), datetime(2026, 11, 25, b))

def wednesday_history():
    records = []
    for day in (4, 11, 18):
        records.append(Record(datetime(2026, 11, day, 19), "alex", True))
        records.append(Record(datetime(2026, 11, day, 10), "alex", False))
    return records

def test_load_history(tmp_path):
    path = tmp_path / "h.csv"
    path.write_text("date,hour,person,attended\n2026-11-04,19,Alex,1\n2026-11-04,19,Sam,0\n")
    assert load_history(path) == [
        Record(datetime(2026, 11, 4, 19), "alex", True),
        Record(datetime(2026, 11, 4, 19), "sam", False),
    ]

def test_unknown_person_is_fifty_fifty():
    model = AttendanceModel([])
    assert model.probability("nobody", datetime(2026, 11, 25, 19)) == 0.5

def test_one_attendance_is_smoothed():
    model = AttendanceModel([Record(evening(0), "a", True)])
    assert 0.5 < model.probability("a", evening(1)) < 1.0

def test_many_attendances_approach_one():
    model = AttendanceModel([Record(evening(w), "a", True) for w in range(30)])
    assert model.probability("a", evening(40)) > 0.95

def test_many_misses_approach_zero():
    model = AttendanceModel([Record(evening(w), "a", False) for w in range(30)])
    assert model.probability("a", evening(40)) < 0.05

def test_empty_bucket_falls_back_to_overall_rate():
    model = AttendanceModel([Record(evening(w), "a", True) for w in range(10)])
    monday_morning = datetime(2026, 11, 23, 9)
    assert model.probability("a", monday_morning) == pytest.approx(11 / 12)

def test_same_weekday_and_time_beats_other_days():
    model = AttendanceModel([Record(evening(w), "a", True) for w in range(5)])
    monday_evening = datetime(2026, 11, 23, 19)
    assert model.probability("a", evening(10)) > model.probability("a", monday_evening)

def test_names_are_case_insensitive():
    model = AttendanceModel([Record(evening(0), "alex", True)])
    assert model.probability("ALEX", evening(1)) == model.probability("alex", evening(1))

def test_score_sum_and_product():
    model = AttendanceModel([])
    people = [Person("x"), Person("y")]
    assert score(model, people, datetime(2026, 11, 25, 19)) == (1.0, 0.25)

def test_best_start_prefers_reliable_time():
    model = AttendanceModel(wednesday_history())
    pick = best_start(model, [Person("alex")], weekday_slot(9, 23), timedelta(hours=2))
    assert pick.start == datetime(2026, 11, 25, 17)
    assert pick.everyone == pytest.approx(0.75)

def test_best_start_none_when_slot_too_short():
    model = AttendanceModel([])
    assert best_start(model, [Person("alex")], weekday_slot(9, 10), timedelta(hours=2)) is None

def test_rank_puts_likelier_slot_first():
    model = AttendanceModel(wednesday_history())
    people = [Person("alex")]
    length = timedelta(hours=2)
    morning = best_start(model, people, weekday_slot(9, 12), length)
    night = best_start(model, people, weekday_slot(17, 22), length)
    assert rank([morning, night])[0] == night