"""The second version: Python does the maths, but the AI still has to work out the dates."""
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

mcp = MCPServer("college", log_level="WARNING", instructions=f"Timetable, attendance and deadlines of one student. Today is {today():%A, %Y-%m-%d}. "
                "Never work out attendance yourself. Use the numbers from the tools.")


@mcp.tool(annotations=READ)
def attendance() -> dict:
    """Attendance in every subject today: the percent, how many of the next classes
    can be missed, and how many must be attended to get back to 75 percent."""
    result = {}
    for (subject,) in connect().execute("SELECT DISTINCT subject FROM attendance"):
        went, held = rules.counts(subject)
        result[subject] = {"went": went, "held": held, "percent": rules.percent(went, held),
                           "can_miss": rules.can_miss(went, held), "must_attend": rules.must_attend(went, held)}
    return result


@mcp.tool(annotations=READ)
def can_i_skip(first_day: date, last_day: date, subject: Subject | None = None) -> dict:
    """Use this for any question about skipping, missing or taking leave.
    For one day, first_day and last_day are the same. Leave subject out to check all of them."""
    if last_day < first_day:
        raise ToolError("last_day is before first_day. Swap them.")
    if first_day < today() or last_day > END:
        raise ToolError(f"Only days from {today()} to {END} can be checked.")
    names = [subject] if subject else list(rules.TIMETABLE)
    return {name: rules.after_leave(name, first_day, last_day) for name in names}


@mcp.tool(annotations=READ)
def classes_on(day: date) -> dict:
    """The classes on one day, with their times. Also says if that day is a holiday."""
    rows = connect().execute("SELECT time, subject FROM timetable WHERE day = ? ORDER BY time", (f"{day:%A}",))
    holiday = HOLIDAYS.get(day.isoformat())
    return {"weekday": f"{day:%A}", "holiday": holiday, "classes": [] if holiday else [dict(r) for r in rows]}


@mcp.tool(annotations=READ)
def deadlines() -> list[dict]:
    """Work that still has to be handed in, soonest first, with the days that are left."""
    rows = connect().execute("SELECT * FROM deadlines WHERE due >= ? ORDER BY due", (today().isoformat(),))
    return [dict(r) | {"days_left": (date.fromisoformat(r["due"]) - today()).days} for r in rows]


@mcp.tool(annotations=WRITE)
def mark_class(subject: Subject, present: bool) -> str:
    """Write down whether the student went to today's class. Only call this when they tell you to."""
    day = today()
    if subject not in [c["subject"] for c in classes_on(day)["classes"]]:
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
