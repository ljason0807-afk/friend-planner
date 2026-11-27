import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from calendar_io import LOCAL_TZ, load_person
from models import Interval

WINDOW = Interval(
    datetime(2026, 11, 22, tzinfo=timezone.utc),
    datetime(2026, 12, 10, tzinfo=timezone.utc),
)

def event(uid, lines):
    return f"BEGIN:VEVENT\nUID:{uid}\nDTSTAMP:20261120T000000Z\n{lines}\nEND:VEVENT\n"

def make(tmp_path, *events):
    text = "BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:-//test//EN\n" + "".join(events) + "END:VCALENDAR\n"
    path = tmp_path / "cal.ics"
    path.write_text(text)
    return path

def utc(month, day, hour):
    return datetime(2026, month, day, hour, tzinfo=timezone.utc)

def test_all_day_event_blocks_whole_day(tmp_path):
    path = make(tmp_path, event("1", "DTSTART;VALUE=DATE:20261128\nDTEND;VALUE=DATE:20261129\nSUMMARY:Trip"))
    expected = Interval(datetime(2026, 11, 28, tzinfo=LOCAL_TZ), datetime(2026, 11, 29, tzinfo=LOCAL_TZ))
    assert load_person("a", path, WINDOW).busy == [expected]

def test_all_day_event_without_end_lasts_one_day(tmp_path):
    path = make(tmp_path, event("2", "DTSTART;VALUE=DATE:20261128\nSUMMARY:Trip"))
    expected = Interval(datetime(2026, 11, 28, tzinfo=LOCAL_TZ), datetime(2026, 11, 29, tzinfo=LOCAL_TZ))
    assert load_person("a", path, WINDOW).busy == [expected]

def test_other_timezone_is_converted(tmp_path):
    lines = "DTSTART;TZID=America/Los_Angeles:20261130T090000\nDTEND;TZID=America/Los_Angeles:20261130T100000\nSUMMARY:Call"
    path = make(tmp_path, event("3", lines))
    assert load_person("a", path, WINDOW).busy == [Interval(utc(11, 30, 17), utc(11, 30, 18))]

def test_recurring_event_expands(tmp_path):
    lines = "DTSTART:20261130T180000Z\nDTEND:20261130T190000Z\nRRULE:FREQ=DAILY;COUNT=3\nSUMMARY:Gym"
    path = make(tmp_path, event("4", lines))
    busy = load_person("a", path, WINDOW).busy
    starts = sorted(b.start.astimezone(timezone.utc) for b in busy)
    assert starts == [utc(11, 30, 18), utc(12, 1, 18), utc(12, 2, 18)]

def test_free_and_cancelled_events_are_ignored(tmp_path):
    free = event("5", "DTSTART:20261130T180000Z\nDTEND:20261130T190000Z\nTRANSP:TRANSPARENT\nSUMMARY:Free")
    cancelled = event("6", "DTSTART:20261201T180000Z\nDTEND:20261201T190000Z\nSTATUS:CANCELLED\nSUMMARY:Off")
    path = make(tmp_path, free, cancelled)
    assert load_person("a", path, WINDOW).busy == []

def test_normal_event_still_blocks(tmp_path):
    path = make(tmp_path, event("7", "DTSTART:20261130T180000Z\nDTEND:20261130T190000Z\nSUMMARY:Class"))
    assert load_person("a", path, WINDOW).busy == [Interval(utc(11, 30, 18), utc(11, 30, 19))]