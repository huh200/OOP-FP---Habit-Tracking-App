import analytics
from db import HabitDatabase
from habit import Habit


def print_habits(habits: list[Habit]) -> None:
    if not habits:
        print("\nNo habits found.")
        return
    print("\n--- Tracked Habits ---")
    for h in habits:
        print(
            f"[{h.habit_id}] {h.name} ({h.periodicity}) | "
            f"Task: {h.task_spec} | "
            f"Total Check-offs: {len(h.completions)} | "
            f"Current Streak: {h.get_current_streak()} | "
            f"Longest Streak: {h.get_longest_streak()}"
        )


def run_cli() -> None:
    """Main interactive loop for the Habit Tracker CLI."""
    db = HabitDatabase("habits.db")
    db.seed_predefined_data()

    while True:
        print("\n===============================")
        print("       HABIT TRACKER CLI       ")
        print("===============================")
        print("1. View all tracked habits")
        print("2. Create a new habit")
        print("3. Complete (check-off) a habit")
        print("4. Delete a habit")
        print("5. Analytics menu")
        print("6. Exit")

        choice = input("\nSelect an option (1-6): ").strip()
        habits = db.get_all_habits()

        if choice == "1":
            print_habits(analytics.get_all_tracked_habits(habits))

        elif choice == "2":
            name = input("Habit name: ").strip()
            task_spec = input("Task specification: ").strip()
            periodicity = input("Periodicity (daily/weekly): ").strip().lower()
            try:
                new_habit = Habit(name=name, task_spec=task_spec, periodicity=periodicity)
                db.add_habit(new_habit)
                print(f"Habit '{name}' created successfully.")
            except Exception as exc:
                print(f"Error creating habit: {exc}")

        elif choice == "3":
            print_habits(habits)
            try:
                habit_id = int(input("\nEnter the ID of the habit to check off: ").strip())
                selected = next((h for h in habits if h.habit_id == habit_id), None)
                if selected:
                    ts = selected.check_off()
                    db.log_completion(habit_id, ts)
                    print(
                        f"Checked off '{selected.name}' at {ts.strftime('%Y-%m-%d %H:%M')}.\n"
                        f"Total Check-offs: {len(selected.completions)} | "
                        f"Current Streak: {selected.get_current_streak()} | "
                        f"Longest Streak: {selected.get_longest_streak()}"
                    )
                else:
                    print("Habit ID not found.")
            except ValueError:
                print("Please enter a valid numeric ID.")

        elif choice == "4":
            print_habits(habits)
            try:
                habit_id = int(input("\nEnter the ID of the habit to delete: ").strip())
                db.delete_habit(habit_id)
                print("Habit deleted.")
            except ValueError:
                print("Please enter a valid numeric ID.")

        elif choice == "5":
            print("\n--- Analytics ---")
            print("a. Filter habits by periodicity")
            print("b. Longest streak across ALL habits")
            print("c. Longest streak for a SPECIFIC habit")
            sub = input("Choose an option (a/b/c): ").strip().lower()

            if sub == "a":
                period = input("Enter periodicity (daily/weekly): ").strip().lower()
                filtered = analytics.get_habits_by_periodicity(habits, period)
                print_habits(filtered)
            elif sub == "b":
                longest = analytics.get_longest_streak_all(habits)
                print(f"\nLongest run streak across all habits: {longest} period(s).")
            elif sub == "c":
                name = input("Enter exact habit name: ").strip()
                streak = analytics.get_longest_streak_for_habit(habits, name)
                if streak is not None:
                    print(f"\nLongest run streak for '{name}': {streak} period(s).")
                else:
                    print(f"\nHabit '{name}' not found.")

        elif choice == "6":
            db.close()
            print("Until next time!")
            break
        else:
            print("Invalid selection. Please enter a number from 1 to 6.")


if __name__ == "__main__":
    run_cli()