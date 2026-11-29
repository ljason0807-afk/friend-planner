# Friend Planner

I decided to do this self project because I realized in my college life that everyone was slowly starting to get busier and busier everyday so I wanted to make something that could allow everyone to hang out at a time when everyone was free. 

## Features
- Reads calendar (.ics) files, including all-day, recurring, and other-time-zone events
- Finds free slots shared by everyone within your daily hours
- Suggests activities that fit each slot's length, time of day, and budget
- Skips outdoor activities when the forecast is rainy, cold, or hot
- Ranks slots using past attendance history

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python3 main.py data/alex.ics data/sam.ics data/jordan.ics data/taylor.ics --days 7 --min-hours 2
```

Full example with every option:

```bash
python3 main.py data/alex.ics data/sam.ics data/jordan.ics data/taylor.ics --days 7 --min-hours 2 --budget 20 --lat 42.47 --lon -70.95 --history data/history.csv --top 3
```

| Option | Meaning | Default |
|---|---|---|
| `files` | one .ics file per person (file name = person's name) | required |
| `--days` | days ahead to search | 7 |
| `--min-hours` | shortest free slot to show | 2 |
| `--from-hour`, `--to-hour` | daily search range | 9, 23 |
| `--budget` | maximum cost per person for activities | 50 |
| `--suggestions` | activities shown per slot | 3 |
| `--activities` | path to an activities JSON file | `activities.json` |
| `--lat`, `--lon` | location for weather (optional) | off |
| `--history` | attendance history CSV (optional) | off |
| `--top` | number of top picks to show | 3 |

## Example output

```
Fri Nov 27  13:00 - 23:00  (10:00:00)
    weather: 20% rain, 48°F
    best start: 19:00 (3.1/4 expected, 38% chance everyone comes)
    - Park or beach day at 13:00 (4:00:00, free)
    - Dinner out at 19:00 (2:00:00, $30)

Top picks
  Fri Nov 27 19:00  (3.1/4 expected, 38% chance everyone comes)
```

## How it works

### models.py
Defines the three data classes everything else uses. `Interval` is a start and end time (immutable, with a `duration` property). `Person` is a name plus a list of busy `Interval`s. `Activity` is a name, length, preferred time of day, cost, and whether it is outdoors.

### scheduler.py
Holds the core logic, with no file reading or printing, so it can be reused later.
- `merge` sorts intervals by start time and combines any that overlap or touch into one.
- `common_free` merges everyone's busy time into a single list, then walks through it to find the gaps inside a search window. Gaps shorter than the minimum length are dropped.
- `daily_windows` builds one search window per day (for example 9am to 11pm), so late-night times are never suggested.

### calendar_io.py
Turns `.ics` calendar files into `Person` objects. It expands recurring events into individual occurrences, converts all-day events into full-day blocks, skips events marked free or cancelled, and makes every time timezone-aware so events from different time zones compare correctly.

### activities.py
Matches activities from `activities.json` to free slots.
- `load_activities` reads the JSON file and converts each entry into an `Activity`.
- `earliest_start` slides through a slot in 30-minute steps and returns the first start where the activity fits, matches the time of day, and (for outdoor activities) has acceptable weather.
- `suggest` drops activities over budget, finds each one's earliest start, ranks them by how much of the slot they fill, and returns the top few.

### weather.py
Fetches the hourly forecast from Open-Meteo (no API key needed).
- `fetch_forecast` downloads hourly rain chance and temperature and returns `None` if the request fails.
- `summarize` finds the forecast hours that overlap an interval and returns the highest rain chance and the average temperature.
- `is_good` decides whether the weather suits an outdoor activity: under 40% rain chance and between 35°F and 95°F. Missing data counts as good.

### history.py
Loads attendance history from a CSV file into records of who was invited to a past hangout and whether they showed up.

### recommender.py
Estimates how likely each person is to show up and ranks free slots by it.
- `AttendanceModel` counts each person's attendance by weekday and time of day. Its `probability` method smooths that count toward the person's overall rate, so little data falls back to their overall rate and lots of data dominates.
- `score` returns the expected number of attendees and the chance that everyone comes for a given start time.
- `best_start` tries start times inside a slot and keeps the one most likely to get everyone there.
- `rank` sorts the best picks across all slots from most to least likely.

### make_fake_history.py
Generates a sample `data/history.csv` with hidden attendance patterns for each fake friend, so the recommender can be built and tested before real history exists.

### main.py
The command-line entry point. It reads the arguments, loads each person's calendar, optionally fetches the weather and loads the history, runs the free-time search for each day, and prints each slot with its weather, best start time, and activity suggestions, followed by the top picks.

### tests/test_scheduler.py
Automated checks for `merge` and `common_free`, covering overlapping, touching, contained, and unsorted intervals, events outside the window, and gaps that are too short.

### tests/test_calendar_io.py
Checks that all-day, other-time-zone, and recurring events block the right times, and that free and cancelled events are ignored.

### tests/test_activities.py
Checks that activities are filtered by length, time of day, and budget, and that the best-fitting ones rank first.

### tests/test_weather.py
Checks the weather rules and that outdoor activities move later or drop out in bad weather while indoor ones are unaffected.

### tests/test_recommender.py
Checks the attendance probability math (smoothing, fallback to the overall rate, case-insensitive names) and that the best start time and slot ranking prefer reliable times.

### data/
Where the `.ics` calendar files and `history.csv` go. The calendar files are git-ignored since calendars are private.

## Data files

- `data/*.ics`: calendar files (git-ignored, since calendars are private)
- `data/history.csv`: columns `date,hour,person,attended` (1 or 0); the included file is generated fake data
- `activities.json`: editable list of activities

## Tests

```bash
python3 -m pytest
```

