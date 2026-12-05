from datetime import datetime, timedelta
from typing import List, Optional


class Habit:
    """Periodic habit that a user can track and complete."""

    VALID_PERIODS = ("daily", "weekly")

    def __init__(
        self,
        name: str,
        task_spec: str,
        periodicity: str,
        created_at: Optional[datetime] = None,
        completions: Optional[List[datetime]] = None,
        habit_id: Optional[int] = None,
    ) -> None:
        """Initialize a Habit instance.

        Args:
            name: Title of the habit.
            task_spec: Describes what action should be completed during the task.
            periodicity: Either 'daily' or 'weekly'.
            created_at: Timestamp when the habit was created. Defaults to now.
            completions: List of timestamps when the habit was completed.
            habit_id: Database primary key ID if persisted.
        """
        if periodicity.lower() not in self.VALID_PERIODS:
            raise ValueError(f"Periodicity must be one of {self.VALID_PERIODS}.")

        self.habit_id = habit_id
        self.name = name
        self.task_spec = task_spec
        self.periodicity = periodicity.lower()
        self.created_at = created_at or datetime.now()
        self.completions: List[datetime] = sorted(completions) if completions else []

    def check_off(self, completed_at: Optional[datetime] = None) -> datetime:
        """Record a task completion at the given timestamp (or current time).
        Args:
            completed_at: Timestamp of completion. Defaults to datetime.now().

        Returns:
            The recorded completion datetime.
        """
        timestamp = completed_at or datetime.now()
        self.completions.append(timestamp)
        self.completions.sort()
        return timestamp

    def _get_period_index(self, dt: datetime) -> int:
        """Convert a datetime into a sequential integer index per period:

        if 'daily', return the proleptic Gregorian ordinal day.
        if 'weekly', return the number of weeks since the Monday of ISO week 1, year 1.
        """
        if self.periodicity == "daily":
            return dt.date().toordinal()
        # Align date to the Monday of its week, then divide ordinal by 7
        monday = dt.date() - timedelta(days=dt.weekday())
        return monday.toordinal() // 7

    def get_longest_streak(self) -> int:
        """Calculate the longest consecutive run streak for this habit.
        Multiple completions within the same period count as satisfying that period once.

        Returns:
            Maximum number of consecutive periods the habit was completed.
        """
        if not self.completions:
            return 0

        # Deduplicate period indices and sort chronologically
        unique_periods = sorted({self._get_period_index(ts) for ts in self.completions})

        longest = 1
        current = 1

        for i in range(1, len(unique_periods)):
            if unique_periods[i] == unique_periods[i - 1] + 1:
                current += 1
                longest = max(longest, current)
            else:
                current = 1

        return longest

    def get_current_streak(self, reference_time: Optional[datetime] = None) -> int:
        """Calculate the active streak up to the reference time.

        A streak remains active if completed in the current period or the immediately
        preceding period (giving the user until the end of the current period).
        """
        if not self.completions:
            return 0

        now = reference_time or datetime.now()
        current_period = self._get_period_index(now)
        unique_periods = sorted({self._get_period_index(ts) for ts in self.completions})

        # If the last completion was older than the previous period, the streak is broken
        if unique_periods[-1] < current_period - 1:
            return 0

        streak = 1
        for i in range(len(unique_periods) - 1, 0, -1):
            if unique_periods[i] == unique_periods[i - 1] + 1:
                streak += 1
            else:
                break

        return streak

    def __repr__(self) -> str:
        return (
            f"Habit(id={self.habit_id}, name='{self.name}', "
            f"periodicity='{self.periodicity}', completions={len(self.completions)})"
        )