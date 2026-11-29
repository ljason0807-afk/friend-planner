import math
from dataclasses import dataclass
from datetime import datetime
from activities import STEP, part_of_day
from models import Interval

PRIOR_STRENGTH = 3

@dataclass(frozen=True)
class Pick:
    slot: Interval
    start: datetime
    expected: float
    everyone: float

def tally(table, key, attended):
    count, total = table.get(key, (0, 0))
    table[key] = (count + int(attended), total + 1)

class AttendanceModel:
    def __init__(self, records):
        self.buckets = {}
        self.totals = {}
        for r in records:
            tally(self.buckets, (r.person, r.when.weekday(), part_of_day(r.when)), r.attended)
            tally(self.totals, r.person, r.attended)

    def overall_rate(self, person):
        attended, total = self.totals.get(person.lower(), (0, 0))
        return (attended + 1) / (total + 2)

    def probability(self, person, when):
        person = person.lower()
        base = self.overall_rate(person)
        attended, total = self.buckets.get((person, when.weekday(), part_of_day(when)), (0, 0))
        return (attended + PRIOR_STRENGTH * base) / (total + PRIOR_STRENGTH)

def score(model, people, when):
    probabilities = [model.probability(p.name, when) for p in people]
    return sum(probabilities), math.prod(probabilities)

def best_start(model, people, slot, length):
    best = None
    start = slot.start
    while start + length <= slot.end:
        expected, everyone = score(model, people, start)
        if best is None or (everyone, expected) > (best.everyone, best.expected):
            best = Pick(slot, start, expected, everyone)
        start += STEP
    return best

def rank(picks):
    return sorted(picks, key=lambda p: (p.everyone, p.expected), reverse=True)