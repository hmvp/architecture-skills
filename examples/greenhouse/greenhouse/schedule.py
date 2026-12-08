"""The Day schedule: Setpoints from a day and a night profile."""

from datetime import time as clock


def parse_clock(text):
    hours, _, minutes = text.partition(":")
    return clock(int(hours), int(minutes or 0))


class DaySchedule:
    def __init__(self, day_start, night_start, day_profile, night_profile):
        self.day_start = parse_clock(day_start)
        self.night_start = parse_clock(night_start)
        self.day_profile = dict(day_profile)
        self.night_profile = dict(night_profile)

    def is_day(self, now):
        t = now.time()
        if self.day_start <= self.night_start:
            return self.day_start <= t < self.night_start
        return t >= self.day_start or t < self.night_start

    def setpoints_at(self, now):
        return dict(self.day_profile if self.is_day(now) else self.night_profile)
