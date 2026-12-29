"""One small file with everything the college knows about this student. All of it is made up."""
import os
import sqlite3
from datetime import date, timedelta
from pathlib import Path

FILE = Path(os.environ.get("COLLEGE_DB", Path(__file__).parent / "college.db"))
START, END = date(2027, 1, 4), date(2027, 4, 30)
HOLIDAYS = {"2027-01-26": "Snow day", "2027-03-22": "Founders' Day", "2027-03-26": "Good Friday"}
TIMETABLE = {
    "Machine Learning": {"Monday": "10:00", "Wednesday": "10:00", "Thursday": "14:00"},
    "Data Structures": {"Monday": "11:00", "Tuesday": "09:00", "Friday": "10:00"},
    "Operating Systems": {"Wednesday": "12:00", "Friday": "14:00"},
    "Maths": {"Tuesday": "11:00", "Thursday": "09:00"},
}
MISSED = {"Machine Learning": 6, "Data Structures": 3, "Operating Systems": 6, "Maths": 4}
DEADLINES = [("Data Structures", "Graphs assignment", "2027-03-17"), ("Machine Learning", "Project report", "2027-03-19"),
             ("Maths", "Problem set 6", "2027-03-24"), ("Operating Systems", "Lab record", "2027-04-02")]


def today() -> date:
    return date.fromisoformat(os.environ.get("TODAY", date.today().isoformat()))


def connect() -> sqlite3.Connection:
    db = sqlite3.connect(FILE)
    db.row_factory = sqlite3.Row
    return db


def class_days(subject: str, first: date, last: date) -> list[str]:
    """Every date between first and last when this subject has a class."""
    days = [first + timedelta(n) for n in range((last - first).days + 1)]
    return [d.isoformat() for d in days if f"{d:%A}" in TIMETABLE[subject] and d.isoformat() not in HOLIDAYS]


def reset(now: date) -> None:
    """Build the file again, as it would look on the morning of `now`."""
    FILE.unlink(missing_ok=True)
    with connect() as db:
        db.executescript("""
            CREATE TABLE timetable (subject TEXT, day TEXT, time TEXT);
            CREATE TABLE attendance (subject TEXT, date TEXT, present INTEGER, PRIMARY KEY (subject, date));
            CREATE TABLE deadlines (subject TEXT, title TEXT, due TEXT);""")
        db.executemany("INSERT INTO timetable VALUES (?, ?, ?)", [(s, d, t) for s, w in TIMETABLE.items() for d, t in w.items()])
        db.executemany("INSERT INTO deadlines VALUES (?, ?, ?)", DEADLINES)
        for subject, missed in MISSED.items():
            held = class_days(subject, START, now - timedelta(1))
            gone = {held[(i + 1) * len(held) // (missed + 1)] for i in range(missed)}
            db.executemany("INSERT INTO attendance VALUES (?, ?, ?)", [(subject, d, int(d not in gone)) for d in held])


if __name__ == "__main__":
    reset(today())
    for row in connect().execute("SELECT subject, SUM(present) went, COUNT(*) held FROM attendance GROUP BY subject"):
        print(f"{row['subject']:18} {row['went']:2} of {row['held']:2}  {100 * row['went'] / row['held']:.1f}%")
