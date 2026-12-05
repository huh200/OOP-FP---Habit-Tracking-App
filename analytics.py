from functools import reduce
from typing import List, Optional
from habit import Habit


def get_all_tracked_habits(habits: List[Habit]) -> List[Habit]:
    """Return a list of all currently tracked habits without mutating the source."""
    return list(habits)


def get_habits_by_periodicity(habits: List[Habit], periodicity: str) -> List[Habit]:
    """Return all habits matching the specified periodicity ('daily' or 'weekly')."""
    target = periodicity.lower()
    return list(filter(lambda h: h.periodicity == target, habits))


def get_longest_streak_for_habit(habits: List[Habit], habit_name: str) -> Optional[int]:
    """Return the longest run streak for a specific habit by name, or None if not found."""
    matched = list(filter(lambda h: h.name.lower() == habit_name.lower(), habits))
    if not matched:
        return None
    return matched[0].get_longest_streak()


def get_longest_streak_all(habits: List[Habit]) -> int:
    """Return the highest run streak across all defined habits using map and reduce."""
    if not habits:
        return 0
    streaks = map(lambda h: h.get_longest_streak(), habits)
    return reduce(lambda acc, val: acc if acc >= val else val, streaks, 0)