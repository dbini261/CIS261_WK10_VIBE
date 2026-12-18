#Deonte Binion
#CIS261
#WK10 VIBE Coding

"""Student Grade Calculator for managing scores and class statistics."""

import csv
import math
import os
import sys


DATA_FILE = "student_grades.txt"
STUDENT_KEYS = ("name", "id", "test1", "test2", "test3", "average", "grade")


def calculate_average(test1, test2, test3):
    """Return the arithmetic mean of the three test scores."""
    return (test1 + test2 + test3) / 3


def calculate_grade(average):
    """Return the letter grade corresponding to an average score."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def get_score(prompt):
    """Prompt until the user enters a valid score between 0 and 100."""
    while True:
        try:
            score = float(input(prompt))
            if not math.isfinite(score) or not 0 <= score <= 100:
                print("Enter a score from 0 to 100.")
                continue
            return score
        except ValueError:
            print("Invalid score. Enter a number from 0 to 100.")


def add_student(students):
    """Collect a student's details and append a correctly structured record."""
    name = input("Student name: ").strip()
    while not name:
        print("Name cannot be empty.")
        name = input("Student name: ").strip()

    student_id = input("Student ID: ").strip()
    while not student_id:
        print("Student ID cannot be empty.")
        student_id = input("Student ID: ").strip()

    test1 = get_score("Test 1 score (0-100): ")
    test2 = get_score("Test 2 score (0-100): ")
    test3 = get_score("Test 3 score (0-100): ")
    average = calculate_average(test1, test2, test3)

    students.append(
        {
            "name": name,
            "id": student_id,
            "test1": test1,
            "test2": test2,
            "test3": test3,
            "average": average,
            "grade": calculate_grade(average),
        }
    )
    print(f"Added {name} (ID: {student_id}).")


def display_students(students):
    """Print all student records in a readable, consistently formatted table."""
    if not students:
        print("No student records to display.")
        return

    print(
        f"{'Name':<22} {'Student ID':<14} {'Test 1':>8} "
        f"{'Test 2':>8} {'Test 3':>8} {'Average':>9} {'Grade':>5}"
    )
    print("-" * 82)
    for student in students:
        print(
            f"{student['name']:<22.22} {student['id']:<14.14} "
            f"{student['test1']:>8.2f} {student['test2']:>8.2f} "
            f"{student['test3']:>8.2f} {student['average']:>9.2f} "
            f"{student['grade']:>5}"
        )


def display_statistics(students):
    """Show the highest, lowest, and overall class average scores."""
    if not students:
        print("No student records are available for class statistics.")
        return

    averages = [student["average"] for student in students]
    print(f"Highest average: {max(averages):.2f}")
    print(f"Lowest average:  {min(averages):.2f}")
    print(f"Class average:   {sum(averages) / len(averages):.2f}")


def search_student(students):
    """Display every record whose name exactly matches the case-insensitive query."""
    if not students:
        print("No student records are available to search.")
        return

    query = input("Enter the student's name to search for: ").strip().casefold()
    matches = [student for student in students if student["name"].casefold() == query]
    if matches:
        display_students(matches)
    else:
        print(f"No student found with the name '{query}'.")


def load_students(filename=DATA_FILE):
    """Load valid pipe-delimited records, reporting malformed rows and file errors."""
    students = []
    try:
        with open(filename, "r", newline="", encoding="utf-8") as data_file:
            reader = csv.reader(data_file, delimiter="|")
            for line_number, row in enumerate(reader, start=1):
                if len(row) != len(STUDENT_KEYS):
                    print(f"Skipping invalid record on line {line_number}: expected 7 fields.")
                    continue
                try:
                    name, student_id = row[0].strip(), row[1].strip()
                    scores = [float(row[index]) for index in (2, 3, 4)]
                    stored_average = float(row[5])
                    if (
                        not name
                        or not student_id
                        or any(not math.isfinite(score) or not 0 <= score <= 100 for score in scores)
                        or not math.isfinite(stored_average)
                        or row[6].strip() not in ("A", "B", "C", "D", "F")
                    ):
                        raise ValueError
                except ValueError:
                    print(f"Skipping invalid record on line {line_number}.")
                    continue

                average = calculate_average(*scores)
                students.append(
                    {
                        "name": name,
                        "id": student_id,
                        "test1": scores[0],
                        "test2": scores[1],
                        "test3": scores[2],
                        "average": average,
                        "grade": calculate_grade(average),
                    }
                )
    except FileNotFoundError:
        return students
    except (OSError, csv.Error) as error:
        print(f"Could not load student records from '{filename}': {error}")
    return students


def save_students(students, filename=DATA_FILE):
    """Write all records in the required pipe-delimited format and report failures."""
    try:
        with open(filename, "w", newline="", encoding="utf-8") as data_file:
            writer = csv.writer(data_file, delimiter="|")
            for student in students:
                writer.writerow(
                    (
                        student["name"],
                        student["id"],
                        f"{student['test1']:.2f}",
                        f"{student['test2']:.2f}",
                        f"{student['test3']:.2f}",
                        f"{student['average']:.2f}",
                        student["grade"],
                    )
                )
        print(f"Saved {len(students)} student record(s) to '{filename}'.")
        return True
    except OSError as error:
        print(f"Could not save student records to '{filename}': {error}")
        return False


def get_menu_choice():
    """Read one menu key so pressing ESC immediately exits in an interactive terminal."""
    prompt = "Choose 1-5, or press ESC to save and exit: "
    if not sys.stdin.isatty():
        return input(prompt).strip()

    print(prompt, end="", flush=True)
    if os.name == "nt":
        import msvcrt

        choice = msvcrt.getwch()
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setraw(file_descriptor)
            choice = sys.stdin.read(1)
        finally:
            termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)

    if choice == "\x1b":
        print("ESC")
        return "ESC"
    print(choice)
    return choice.strip()


def main():
    """Load existing data and run the menu until the user saves and exits."""
    students = load_students()
    if students:
        print(f"Loaded {len(students)} student record(s) from '{DATA_FILE}'.")
    else:
        print("No saved student records found. Start by adding a student.")

    while True:
        print(
            "\nStudent Grade Calculator\n"
            "1. Add a student\n"
            "2. Display all students\n"
            "3. Display class statistics\n"
            "4. Search by student name\n"
            "5. Save and exit"
        )
        choice = get_menu_choice()

        if choice == "1":
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            display_statistics(students)
        elif choice == "4":
            search_student(students)
        elif choice in ("5", "ESC", "\x1b"):
            save_students(students)
            print("Goodbye.")
            break
        else:
            print("Invalid menu choice. Choose 1, 2, 3, 4, or 5.")


if __name__ == "__main__":
    main()