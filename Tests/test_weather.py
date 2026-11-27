import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from activities import earliest_start, suggest
from models import Activity, Interval
from weather import is_good, summarize

def t(h, m=0):
    return datetime(2026, 11, 25, h, m, tzinfo=timezone.utc)

def slot(a, b):
    return Interval(t(a), t(b))

def forecast_from(hours):
    return {t(h): values for h, values in hours.items()}

def outdoor(hours=2):
    return Activity("hike", timedelta(hours=hours), "any", 0, True)

def indoor(hours=2):
    return Activity("movie", timedelta(hours=hours), "any", 0, False)

def test_dry_and_mild_is_good():
    f = forecast_from({10: (10, 60), 11: (10, 60)})
    assert is_good(f, slot(10, 12))

def test_rain_is_bad():
    f = forecast_from({10: (80, 60), 11: (10, 60)})
    assert not is_good(f, slot(10, 12))

def test_cold_is_bad():
    f = forecast_from({10: (0, 20), 11: (0, 20)})
    assert not is_good(f, slot(10, 12))

def test_hot_is_bad():
    f = forecast_from({10: (0, 99), 11: (0, 99)})
    assert not is_good(f, slot(10, 12))

def test_no_data_counts_as_good():
    assert is_good({}, slot(10, 12))

def test_summarize_max_rain_and_average_temp():
    f = forecast_from({10: (20, 50), 11: (60, 70)})
    assert summarize(f, slot(10, 12)) == (60, 60)

def test_outdoor_start_moves_past_rain():
    f = forecast_from({h: (80 if h < 11 else 10, 60) for h in range(9, 17)})
    assert earliest_start(outdoor(), slot(9, 17), f) == t(11)

def test_outdoor_dropped_when_all_rain():
    f = forecast_from({h: (90, 60) for h in range(9, 17)})
    assert suggest([outdoor()], slot(9, 17), 50, forecast=f) == []

def test_indoor_ignores_weather():
    f = forecast_from({h: (90, 60) for h in range(9, 17)})
    result = suggest([indoor()], slot(9, 17), 50, forecast=f)
    assert [a.name for a, _ in result] == ["movie"]

def test_no_forecast_leaves_outdoor_alone():
    result = suggest([outdoor()], slot(9, 17), 50)
    assert [a.name for a, _ in result] == ["hike"]