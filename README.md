<<<<<<< HEAD
## How it works

### models.py
Defines the two data classes everything else uses. `Interval` is a start and end time (immutable, with a `duration` property). `Person` is a name plus a list of busy `Interval`s.

### scheduler.py
Holds the core logic, with no file reading or printing, so it can be reused later.
- `merge` sorts intervals by start time and combines any that overlap or touch into one.
- `common_free` merges everyone's busy time into a single list, then walks through it to find the gaps inside a search window. Gaps shorter than the minimum length are dropped.
- `daily_windows` builds one search window per day (for example 9am to 11pm), so late-night times are never suggested.

### calendar_io.py
Turns `.ics` calendar files into `Person` objects. It expands recurring events into individual occurrences, converts all-day events into full-day blocks, and makes every time timezone-aware so events from different time zones compare correctly.

### main.py
The command-line entry point. It reads the arguments (calendar files, number of days, minimum slot length, daily hours), loads each person's calendar, runs the free-time search for each day, and prints the results.

### tests/test_scheduler.py
Automated checks for `merge` and `common_free`, covering overlapping, touching, contained, and unsorted intervals, events outside the window, and gaps that are too short.

### data/
Where the `.ics` calendar files go. They are git-ignored since calendars are private.
=======
## How it works

### models.py
Defines the two data classes everything else uses. `Interval` is a start and end time (immutable, with a `duration` property). `Person` is a name plus a list of busy `Interval`s.

### scheduler.py
Holds the core logic, with no file reading or printing, so it can be reused later.
- `merge` sorts intervals by start time and combines any that overlap or touch into one.
- `common_free` merges everyone's busy time into a single list, then walks through it to find the gaps inside a search window. Gaps shorter than the minimum length are dropped.
- `daily_windows` builds one search window per day (for example 9am to 11pm), so late-night times are never suggested.

### calendar_io.py
Turns `.ics` calendar files into `Person` objects. It expands recurring events into individual occurrences, converts all-day events into full-day blocks, and makes every time timezone-aware so events from different time zones compare correctly.

### main.py
The command-line entry point. It reads the arguments (calendar files, number of days, minimum slot length, daily hours), loads each person's calendar, runs the free-time search for each day, and prints the results.

### tests/test_scheduler.py
Automated checks for `merge` and `common_free`, covering overlapping, touching, contained, and unsorted intervals, events outside the window, and gaps that are too short.

### data/
Where the `.ics` calendar files go. They are git-ignored since calendars are private.
>>>>>>> 198d70f (Add activity matcher)
