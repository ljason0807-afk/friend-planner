import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from models import Interval, Person
from scheduler import common_free, merge

def t(h, m=0):
    return datetime(2026, 11, 25, h, m)

def iv(a, b):
    return Interval(t(a), t(b))

def test_merge_overlapping():
    assert merge([iv(9, 11), iv(10, 12)]) == [iv(9, 12)]

def test_merge_touching():
    assert merge([iv(9, 10), iv(10, 11)]) == [iv(9, 11)]

def test_merge_contained():
    assert merge([iv(9, 12), iv(10, 11)]) == [iv(9, 12)]

def test_merge_separate():
    assert merge([iv(9, 10), iv(11, 12)]) == [iv(9, 10), iv(11, 12)]

def test_merge_unsorted():
    assert merge([iv(11, 12), iv(9, 10)]) == [iv(9, 10), iv(11, 12)]

def test_merge_empty():
    assert merge([]) == []

def test_common_free_two_people():
    people = [Person("a", [iv(10, 11)]), Person("b", [iv(10, 12)])]
    assert common_free(people, iv(9, 17), timedelta(hours=1)) == [iv(9, 10), iv(12, 17)]

def test_nobody_busy():
    assert common_free([Person("a")], iv(9, 17), timedelta(hours=1)) == [iv(9, 17)]

def test_busy_outside_window():
    people = [Person("a", [iv(7, 10), iv(16, 20)])]
    assert common_free(people, iv(9, 17), timedelta(hours=1)) == [iv(10, 16)]

def test_short_gap_filtered():
    people = [Person("a", [iv(9, 10), iv(10, 12)]), Person("b", [iv(12, 16)])]
    assert common_free(people, iv(9, 17), timedelta(hours=2)) == []

def test_gap_exactly_min_length():
    people = [Person("a", [iv(9, 10), iv(12, 17)])]
    assert common_free(people, iv(9, 17), timedelta(hours=2)) == [iv(10, 12)]