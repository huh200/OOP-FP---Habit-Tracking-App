import os
import unittest
from datetime import datetime, timedelta
import analytics
from db import HabitDatabase
from habit import Habit


class TestHabitTracker(unittest.TestCase):
    """Unit test for Habit OOP logic, SQLite persistence, and FP analytics."""

    def setUp(self) -> None:
        """Create a temporary test database seeded with 4 weeks of fixture data."""
        self.test_db_path = "test_habits.db"
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)

        self.db = HabitDatabase(self.test_db_path)
        self.ref_now = datetime(2026, 5, 1, 12, 0, 0)
        self.db.seed_predefined_data(reference_now=self.ref_now)
        self.habits = self.db.get_all_habits()

    def tearDown(self) -> None:
        """Close connection and remove temporary test database."""
        self.db.close()
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)

    def test_predefined_fixture_count(self) -> None:
        """Verify 5 predefined habits exist with both daily and weekly periodicities."""
        self.assertEqual(len(self.habits), 5)
        daily = analytics.get_habits_by_periodicity(self.habits, "daily")
        weekly = analytics.get_habits_by_periodicity(self.habits, "weekly")
        self.assertEqual(len(daily), 3)
        self.assertEqual(len(weekly), 2)

    def test_longest_streak_all(self) -> None:
        """Verify the longest streak across all habits is 28 (Exercise)."""
        self.assertEqual(analytics.get_longest_streak_all(self.habits), 28)

    def test_longest_streak_specific(self) -> None:
        """Verify longest streak calculations for individual daily and weekly habits."""
        self.assertEqual(analytics.get_longest_streak_for_habit(self.habits, "Drink Water"), 14)
        self.assertEqual(analytics.get_longest_streak_for_habit(self.habits, "Read Book"), 4)
        self.assertEqual(analytics.get_longest_streak_for_habit(self.habits, "Meal Prep"), 4)
        self.assertEqual(analytics.get_longest_streak_for_habit(self.habits, "Water Plants"), 2)
        self.assertIsNone(analytics.get_longest_streak_for_habit(self.habits, "NonExistent"))

    def test_check_off_and_persistence(self) -> None:
        """Verify creating a habit, checking it off, and reloading from SQLite."""
        new_habit = Habit("Meditate", "10 minutes mindfulness", "daily", created_at=self.ref_now)
        saved = self.db.add_habit(new_habit)

        ts1 = self.ref_now
        ts2 = self.ref_now + timedelta(days=1)
        saved.check_off(ts1)
        saved.check_off(ts2)
        self.db.log_completion(saved.habit_id, ts1)
        self.db.log_completion(saved.habit_id, ts2)

        reloaded = [h for h in self.db.get_all_habits() if h.name == "Meditate"][0]
        self.assertEqual(reloaded.get_longest_streak(), 2)


if __name__ == "__main__":
    unittest.main()