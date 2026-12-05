import sqlite3
from datetime import datetime, timedelta
from typing import List, Optional
from habit import Habit


class HabitDatabase:
    """Manages SQLite persistence for Habit objects and their completion logs."""

    def __init__(self, db_path: str = "habits.db") -> None:
        """Initialize connection and create tables if they do not already exist."""
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self._create_tables()

    def _create_tables(self) -> None:
        """Create normalized tables for habits and completions."""
        with self.conn:
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS habits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    task_spec TEXT NOT NULL,
                    periodicity TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS completions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    habit_id INTEGER NOT NULL,
                    completed_at TEXT NOT NULL,
                    FOREIGN KEY (habit_id) REFERENCES habits(id) ON DELETE CASCADE
                )
                """
            )

    def add_habit(self, habit: Habit) -> Habit:
        """Save a new Habit and any pre-existing completions to the database."""
        with self.conn:
            cursor = self.conn.execute(
                """
                INSERT INTO habits (name, task_spec, periodicity, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    habit.name,
                    habit.task_spec,
                    habit.periodicity,
                    habit.created_at.isoformat(),
                ),
            )
            habit.habit_id = cursor.lastrowid

            for ts in habit.completions:
                self.conn.execute(
                    "INSERT INTO completions (habit_id, completed_at) "
                    "VALUES (?, ?)",
                    (habit.habit_id, ts.isoformat()),
                )
        return habit

    def log_completion(self, habit_id: int, completed_at: datetime) -> None:
        """Persist a single completion event for an existing habit."""
        with self.conn:
            self.conn.execute(
                "INSERT INTO completions (habit_id, completed_at) VALUES (?, ?)",
                (habit_id, completed_at.isoformat()),
            )

    def delete_habit(self, habit_id: int) -> None:
        """Remove a habit and its completion records from the database."""
        with self.conn:
            self.conn.execute("DELETE FROM completions WHERE habit_id = ?", (habit_id,))
            self.conn.execute("DELETE FROM habits WHERE id = ?", (habit_id,))

    def get_all_habits(self) -> List[Habit]:
        """Load all persisted habits along with their completion timestamps."""
        cursor = self.conn.execute(
            "SELECT id, name, task_spec, periodicity, created_at FROM habits"
        )
        habits: List[Habit] = []

        for row in cursor.fetchall():
            habit_id, name, task_spec, periodicity, created_at_str = row
            comp_cursor = self.conn.execute(
                "SELECT completed_at FROM completions WHERE habit_id = ?",
                (habit_id,),
            )
            completions = [
                datetime.fromisoformat(c_row[0]) for c_row in comp_cursor.fetchall()
            ]
            habits.append(
                Habit(
                    habit_id=habit_id,
                    name=name,
                    task_spec=task_spec,
                    periodicity=periodicity,
                    created_at=datetime.fromisoformat(created_at_str),
                    completions=completions,
                )
            )
        return habits

    def seed_predefined_data(self, reference_now: Optional[datetime] = None) -> None:
        """Populate 5 predefined habits with 4 weeks (28 days) of sample tracking data."""
        if self.get_all_habits():
            return  # Avoid duplicating seed data if database already has records

        now = reference_now or datetime.now()
        start_date = now - timedelta(days=28)

        # 1. Daily habit: 14-day uninterrupted streak in weeks 3-4, partial in weeks 1-2
        water_completions = [
            start_date + timedelta(days=d)
            for d in list(range(0, 10)) + list(range(14, 28))
        ]
        # 2. Daily habit: Perfect 28-day streak
        exercise_completions = [start_date + timedelta(days=d) for d in range(28)]
        # 3. Daily habit: Sporadic completions (max streak: 4 days)
        reading_completions = [
            start_date + timedelta(days=d)
            for d in [1, 2, 3, 4, 8, 10, 15, 16, 17, 22, 25]
        ]
        # 4. Weekly habit: Completed all 4 weeks (4-week streak)
        groceries_completions = [start_date + timedelta(weeks=w) for w in range(4)]
        # 5. Weekly habit: Completed weeks 0, 1, and 3 (missed week 2 -> max streak: 2)
        water_plants_completions = [start_date + timedelta(weeks=w) for w in [0, 1, 3]]

        predefined = [
            Habit("Drink Water", "Drink 2 liters of water", "daily", start_date, water_completions),
            Habit("Exercise", "30 minutes of cardio or strength training", "daily", start_date, exercise_completions),
            Habit("Read Book", "Read at least 20 pages", "daily", start_date, reading_completions),
            Habit("Meal Prep", "Plan and prep weekly groceries", "weekly", start_date, groceries_completions),
            Habit("Water Plants", "Water the plants in the apartment", "weekly", start_date, water_plants_completions),
        ]

        for habit in predefined:
            self.add_habit(habit)

    def close(self) -> None:
        """Close the SQLite database connection."""
        self.conn.close()