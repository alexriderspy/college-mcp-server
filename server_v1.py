"""The first version: it hands over the raw rows, and leaves the rest to the AI."""
from mcp.server import MCPServer

from college.db import connect, today

mcp = MCPServer("college", log_level="WARNING")


@mcp.tool()
def get_attendance(subject: str) -> list[dict]:
    """Get attendance."""
    rows = connect().execute("SELECT date, present FROM attendance WHERE subject = ?", (subject,))
    return [dict(r) for r in rows]


@mcp.tool()
def get_timetable() -> list[dict]:
    """Get timetable."""
    return [dict(r) for r in connect().execute("SELECT * FROM timetable")]


@mcp.tool()
def get_deadlines() -> list[dict]:
    """Get deadlines."""
    return [{"today": today().isoformat()}] + [dict(r) for r in connect().execute("SELECT * FROM deadlines")]


if __name__ == "__main__":
    mcp.run()
