# College MCP server

Ask your AI "can I skip Machine Learning this Thursday?" and get an answer from your real attendance.

An MCP server in Python, with a small SQLite database, five tools, one resource, one prompt, tests and an eval.
The student in the database is made up.

| tool | what it does |
|---|---|
| `attendance` | percent for every subject, and how many classes you can still miss |
| `can_i_skip` | what happens if you miss some days |
| `classes_on` | the classes on one day, and holidays |
| `deadlines` | what is due, and in how many days |
| `mark_class` | saves if you went to a class today |

## Run it

You need Python 3.11 or newer.

    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    export TODAY=2027-03-15         # the made-up semester runs from January to April 2027
    python college/db.py            # makes college.db

Plug it into an app (use the full path of `python` and `server.py`):

    claude mcp add college -- python server.py
    codex mcp add college -- python server.py

Or ask it from the tiny client, with a free AI on your laptop ([Ollama](https://ollama.com), `ollama pull qwen2.5:7b`):

    python chat.py "Can I skip Machine Learning this Thursday?"

## On the web

    python -c "import secrets; print(secrets.token_urlsafe(32))"    # a new token
    export COLLEGE_TOKEN=paste-it-here
    python online.py                # http://127.0.0.1:8000/mcp

Every request needs the header `Authorization: Bearer <your token>`. Put it behind HTTPS before you open it to the internet.

## Test it

    python -m pytest tests
    python evals/run.py              # 24 questions, four ways
    python evals/run.py fresh        # 10 questions it has never seen

`server_v1.py` and `server_v2.py` are the first two versions, kept so you can compare them.

## Results

Qwen 2.5 7B, free, on a laptop:

| | right |
|---|---|
| no server | 4 of 24 |
| first server (raw rows) | 8 of 24 |
| second server (finished numbers) | 15 of 24 |
| final server | 24 of 24 |
| final server, 10 questions it had never seen | 9 of 10 |

I read the mistakes on the 24 while I was building, so the last row is the one to trust.
