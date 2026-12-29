"""An MCP server for one student's college data. Any AI app that speaks MCP can use it."""
from datetime import date
from typing import Literal

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import ToolAnnotations

from college import rules
from college.db import END, HOLIDAYS, connect, today

Subject = Literal["Machine Learning", "Data Structures", "Operating Systems", "Maths"]
READ = ToolAnnotations(read_only_hint=True)
WRITE = ToolAnnotations(read_only_hint=False, destructive_hint=True, idempotent_hint=True)

def to_date(word: str) -> date:
    try:
        day = rules.to_date(word)
    except ValueError:
        raise ToolError(f"I don't know the day '{word}'. Use today, tomorrow, a weekday, or a date like 2027-04-05. "
                        "If the question is how many classes, use the attendance tool.")
    if not today() <= day <= END:
        raise ToolError(f"Only days from {today()} to {END} can be checked.")
    return day


mcp = MCPServer("college", log_level="WARNING", instructions=(
    f"Timetable, attendance and deadlines of one student. Today is {today():%A, %Y-%m-%d}. "
    "Never work out attendance yourself. Use the numbers from the tools."))


@mcp.tool(annotations=READ)
def attendance() -> dict:
    """Attendance in every subject right now, how many classes can be missed, and how many must be attended.
    went, missed and held are numbers of classes so far.
    can_miss_next: how many of the next classes can be missed in a row, and still be at 75 percent.
    must_attend_next: how many of the next classes to go to in a row, to get back to 75 percent."""
    result = {}
    for (subject,) in connect().execute("SELECT DISTINCT subject FROM attendance"):
        went, held = rules.counts(subject)
        result[subject] = {"went": went, "missed": held - went, "held": held, "percent": rules.percent(went, held),
                           "can_miss_next": rules.can_miss(went, held), "must_attend_next": rules.must_attend(went, held)}
    return result


@mcp.tool(annotations=READ)
def can_i_skip(days: list[str], subject: Subject | None = None) -> dict:
    """What happens if the student skips or misses classes on days they name. Not for how many classes.
    days: copy the words the student used, like ["tomorrow"], ["Thursday"] or ["2027-04-05"].
    This whole week is ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"].
    Leave subject out to check all of them."""
    if not days:
        raise ToolError("Which days? Send at least one, like ['Thursday']. For how many classes, use the attendance tool.")
    dates = [to_date(d) for d in days]
    names = [subject] if subject else list(rules.TIMETABLE)
    return {name: rules.if_missed(name, dates) for name in names}


@mcp.tool(annotations=READ)
def classes_on(day: str) -> dict:
    """The classes on one day, with their times. Also says if that day is a holiday.
    day: as the student said it, like "today", "Friday" or "2027-04-05"."""
    date_ = to_date(day)
    rows = connect().execute("SELECT time, subject FROM timetable WHERE day = ? ORDER BY time", (f"{date_:%A}",))
    holiday = HOLIDAYS.get(date_.isoformat())
    return {"day": f"{date_:%A %Y-%m-%d}", "holiday": holiday, "classes": [] if holiday else [dict(r) for r in rows]}


@mcp.tool(annotations=READ)
def deadlines() -> list[dict]:
    """Work that still has to be handed in, soonest first, with the days that are left."""
    rows = connect().execute("SELECT * FROM deadlines WHERE due >= ? ORDER BY due", (today().isoformat(),))
    return [dict(r) | {"days_left": (date.fromisoformat(r["due"]) - today()).days} for r in rows]


@mcp.tool(annotations=WRITE)
def mark_class(subject: Subject, present: bool) -> str:
    """Write down whether the student went to today's class. Only call this when they tell you to."""
    day = today()
    if subject not in [c["subject"] for c in classes_on("today")["classes"]]:
        raise ToolError(f"There is no {subject} class today.")
    with connect() as db:
        db.execute("INSERT OR REPLACE INTO attendance VALUES (?, ?, ?)", (subject, day.isoformat(), present))
    return f"Saved: {subject} on {day}, {'present' if present else 'absent'}."


@mcp.resource("college://rules")
def college_rules() -> str:
    """The attendance rules of the college."""
    return f"You need {rules.NEEDED} percent in every subject to sit the exam. The last class is on {END}."


@mcp.prompt()
def plan_my_week() -> str:
    """Plan this week around classes, deadlines and attendance."""
    return (f"Today is {today():%A, %d %B %Y}. Look at my attendance, my deadlines and my classes this week. "
            "Make a short plan: what to work on each day, and which classes I must not miss.")


if __name__ == "__main__":
    mcp.run()
