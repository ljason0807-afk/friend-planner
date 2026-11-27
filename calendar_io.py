from datetime import datetime, time, timedelta
import recurring_ical_events
from icalendar import Calendar
from models import Interval, Person

LOCAL_TZ = datetime.now().astimezone().tzinfo

def to_datetime(value):
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=LOCAL_TZ)
    return datetime.combine(value, time.min, tzinfo=LOCAL_TZ)

def event_interval(event):
    start_raw = event.decoded("dtstart")
    start = to_datetime(start_raw)
    if "dtend" in event:
        end = to_datetime(event.decoded("dtend"))
    elif "duration" in event:
        end = start + event.decoded("duration")
    elif not isinstance(start_raw, datetime):
        end = start + timedelta(days=1)
    else:
        end = start
    return Interval(start, end)

def is_blocking(event):
    if str(event.get("transp", "OPAQUE")).upper() == "TRANSPARENT":
        return False
    if str(event.get("status", "")).upper() == "CANCELLED":
        return False
    return True

def load_person(name, path, window):
    with open(path, "rb") as f:
        cal = Calendar.from_ical(f.read())
    events = recurring_ical_events.of(cal).between(window.start, window.end)
    busy = [event_interval(e) for e in events if is_blocking(e)]
    return Person(name, [b for b in busy if b.end > b.start])