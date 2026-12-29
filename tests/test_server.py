"""Quick tests: no AI needed. We call the server the same way an AI app would."""
import asyncio
import importlib
import json
from datetime import date

import httpx
import pytest
from mcp import Client


@pytest.fixture()
def server(tmp_path, monkeypatch):
    monkeypatch.setenv("TODAY", "2027-03-15")
    from college import db
    monkeypatch.setattr(db, "FILE", tmp_path / "college.db")
    db.reset(date(2027, 3, 15))
    import server
    return importlib.reload(server)


def call(server, tool, **args):
    async def go():
        async with Client(server.mcp) as client:
            result = await client.call_tool(tool, args)
            return result.is_error, result.content[0].text
    error, text = asyncio.run(go())
    return text if error else json.loads(text) if text[0] in "{[" else text


def test_percent_and_spare_classes(server):
    got = call(server, "attendance")
    assert got["Machine Learning"] == {"went": 24, "missed": 6, "held": 30, "percent": 80.0, "can_miss_next": 2, "must_attend_next": 0}
    assert got["Operating Systems"]["must_attend_next"] == 4


def test_exactly_75_is_enough(server):
    got = call(server, "can_i_skip", days=["tomorrow"], subject="Maths")
    assert got["Maths"]["percent_after"] == 75.0 and got["Maths"]["still_allowed"]


def test_rounding_never_lets_you_in(server):
    from college.rules import allowed, percent
    assert percent(7496, 10000) == 75.0 and not allowed(7496, 10000)


def test_a_whole_week(server):
    got = call(server, "can_i_skip", days=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"])
    assert [s for s, r in got.items() if r["still_allowed"]] == ["Data Structures"]


def test_thursday_means_this_thursday(server):
    got = call(server, "can_i_skip", days=["thursday"], subject="Machine Learning")["Machine Learning"]
    assert got["classes_missed"] == ["Thursday 2027-03-18"] and got["percent_after"] == 78.8


def test_missing_only_some_days(server):
    got = call(server, "can_i_skip", days=["Monday", "Thursday"], subject="Machine Learning")["Machine Learning"]
    assert len(got["classes_missed"]) == 2 and got["percent_after"] == 75.8


def test_holidays_dont_count(server):
    got = call(server, "can_i_skip", days=["2027-03-22"])
    assert all(r["classes_missed"] == [] for r in got.values())
    assert call(server, "classes_on", day="2027-03-22")["holiday"] == "Founders' Day"


@pytest.mark.parametrize("args", [
    {"days": ["Thursday"], "subject": "Physics"},
    {"days": ["2027-03-01"]},
    {"days": ["2027-05-20"]},
    {"days": ["someday"]},
    {"days": []},
])
def test_wrong_questions_get_an_error(server, args):
    assert call(server, "can_i_skip", **args).startswith("Error")


def test_marking_twice_counts_once(server):
    for _ in range(2):
        call(server, "mark_class", subject="Machine Learning", present=True)
    assert call(server, "attendance")["Machine Learning"]["held"] == 31


def test_no_class_no_mark(server):
    assert "no Maths class today" in call(server, "mark_class", subject="Maths", present=True)


def test_only_one_tool_can_write(server):
    async def go():
        async with Client(server.mcp) as client:
            return [t.name for t in (await client.list_tools()).tools if not t.annotations.read_only_hint]
    assert asyncio.run(go()) == ["mark_class"]


@pytest.mark.parametrize("header", [{}, {"Authorization": "Bearer guess"}])
def test_online_needs_the_token(server, monkeypatch, header):
    monkeypatch.setenv("COLLEGE_TOKEN", "test-token")
    import online
    app = importlib.reload(online).app

    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app), base_url="http://localhost") as web:
            return (await web.post("/mcp", json={}, headers=header)).status_code
    assert asyncio.run(go()) == 401
