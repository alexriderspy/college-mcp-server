"""The attendance maths. Plain Python, so the answer is the same every time."""
from datetime import date, timedelta

from .db import END, TIMETABLE, class_days, connect, today

NEEDED = 75


def percent(went: int, held: int) -> float:
    return round(100 * went / held, 1)


def allowed(went: int, held: int) -> bool:
    return went * 100 >= NEEDED * held


def counts(subject: str) -> tuple[int, int]:
    """How many classes were held so far, and how many you went to."""
    row = connect().execute("SELECT SUM(present) went, COUNT(*) held FROM attendance WHERE subject = ?", (subject,)).fetchone()
    return row["went"], row["held"]


def can_miss(went: int, held: int) -> int:
    """How many of the next classes you can miss in a row and still be allowed."""
    n = 0
    while allowed(went, held + n + 1):
        n += 1
    return n


def must_attend(went: int, held: int) -> int:
    """How many of the next classes you have to go to, to be back at 75 percent."""
    n = 0
    while not allowed(went + n, held + n):
        n += 1
    return n


def to_date(word: str) -> date:
    """Turn 'today', 'Thursday' or '2027-03-18' into a date. A weekday means the next one, counting today."""
    word, now = word.strip().lower(), today()
    if word in ("today", "tomorrow"):
        return now + timedelta(word == "tomorrow")
    for n in range(7):
        if f"{now + timedelta(n):%A}".lower() == word:
            return now + timedelta(n)
    return date.fromisoformat(word)


def if_missed(subject: str, days: list[date]) -> dict:
    """Go to every class until the last of these days, and miss only the ones on these days."""
    went, held = counts(subject)
    missed = []
    for day in class_days(subject, today(), max(days)):
        held += 1
        if date.fromisoformat(day) in days:
            missed.append(f"{date.fromisoformat(day):%A} {day}")
        else:
            went += 1
    ok, after = allowed(went, held), percent(went, held)
    verdict = f"yes, {after} percent, still allowed in the exam" if ok else f"no, {after} percent, not allowed in the exam"
    return {"verdict": verdict, "classes_missed": missed, "percent_after": after, "still_allowed": ok}


def after_leave(subject: str, first: date, last: date) -> dict:
    """Go to every class before `first`, then miss everything up to `last`."""
    now = today()
    went, held = counts(subject)
    before = class_days(subject, now, first - timedelta(1))
    missed = class_days(subject, max(first, now), min(last, END))
    went, held = went + len(before), held + len(before) + len(missed)
    return {"classes_missed": missed, "percent_after": percent(went, held), "still_allowed": allowed(went, held)}
