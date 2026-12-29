"""Ask all the questions four ways: no server, the first server, the second one, and the final one."""
import asyncio
import json
import os
import re
import sys
import time
from datetime import date
from pathlib import Path

os.environ["TODAY"] = "2027-03-15"  # the made-up semester, so the server and the questions agree on the date
sys.path.insert(0, str(Path(__file__).parent.parent))
from chat import MODEL, ask, local  # noqa: E402
from college.db import reset  # noqa: E402
from evals.questions import FRESH, NEW, QUESTIONS  # noqa: E402

DAY = "Today is Monday, 2027-03-15. You help one college student. A subject needs 75 percent attendance. "
FORMATS = {str: "\nEnd with one last line, exactly ANSWER: yes or ANSWER: no",
           tuple: "\nEnd with one last line, exactly like ANSWER: yes, 90.5 or ANSWER: no, 60.5",
           int: "\nEnd with one last line that has only the number, like ANSWER: 7",
           float: "\nEnd with one last line that has only the number, like ANSWER: 60.5"}
WAYS = {"no server": None, "first server": local("server_v1.py"), "second server": local("server_v2.py"), "final server": local("server.py")}


def right(reply: str, want) -> bool:
    """Read the ANSWER line, or else the last line. Every word and number we want has to be in it."""
    line = re.split(r"ANSWER:", reply, flags=re.I)[-1].lower() if "answer:" in reply.lower() else (reply.strip().lower().splitlines() or [""])[-1]
    words, numbers = re.findall(r"[a-z]+", line), [float(n) for n in re.findall(r"\d+(?:\.\d+)?", line)]
    return all((words[:1] == [w]) if isinstance(w, str) else (numbers[:1] != [] and abs(numbers[0] - w) < 0.06)
               for w in (want if isinstance(want, tuple) else (want,)))


async def main(ways, questions, name=""):
    for way in ways:
        rows = []
        for question, want in questions:
            reset(date(2027, 3, 15))
            start = time.time()
            reply, used = await ask(question + FORMATS[type(want)], WAYS[way], DAY)
            ok = right(reply, want)
            rows.append({"q": question, "want": want, "ok": ok, "reply": reply, "tools": used, "s": round(time.time() - start, 1)})
            print("PASS" if ok else "FAIL", question[:80], "| want", want, "|", reply.strip()[-50:].replace("\n", " "), flush=True)
        print(f"{way}: {sum(r['ok'] for r in rows)} of {len(rows)} right\n", flush=True)
        with open(f"evals/{MODEL.replace(':', '-')} {way}{name}.json", "w") as f:
            json.dump(rows, f, indent=1)


if __name__ == "__main__":
    if sys.argv[1:] in (["new"], ["fresh"]):
        asyncio.run(main(["final server"], NEW if sys.argv[1] == "new" else FRESH, " " + sys.argv[1]))
    else:
        asyncio.run(main(sys.argv[1:] or WAYS, QUESTIONS))
