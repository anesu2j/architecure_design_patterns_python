# architecure_design_patterns_python

A small calorie app for the architecture and design-patterns labs. One Python file stores activities, workout logs, and a user profile in local JSON files, then asks a public macros service for daily diet targets.

## What you can achieve

The app calculates calories from an activity and how long you do it. A session of running, walking, or any other saved activity becomes a number of calories burned, and those sessions can be added up for the last day, week, or month.

That is enough for a few real uses:

- Check how many calories a workout burns before or after you do it.
- Keep a log of sessions, drop the last one if it was entered by mistake, and see whether the week has passed a 500 kcal exercise notice.
- Add a sport that is not in the starter list, with its own calories per hour.
- Save age, gender, weight, height, and a goal to lose, maintain, or gain weight.
- Turn that profile and the recent workouts into daily targets for calories, protein, carbohydrates, and fat.

Together, this is a small activity log that connects what you did with what you might eat.

## Current architecture

This is the as-is picture. Update it when a refactor moves a responsibility out of `app.py`.

```mermaid
graph TB
    client[HTTP client]

    subgraph Handlers
        getAct[GET activities]
        postAct[POST activities]
        postLog[POST log]
        undo[POST undo]
        getNotes[GET notices]
        getCal[GET calories]
        postUser[POST user]
        stats[GET stats]
        targets[GET targets]
    end

    client --> requestLogger[request_log decorator]
    requestLogger --> Handlers
    requestLogger -->|updates| requests[Requests in singleton/requests.py]
    stats -->|reads| requests

    factory[factories/records.py]
    caloriesBuilder[builders/calories_response.py]
    dataModels[models/data.py]
    enums[models/enums.py]
    constants[models/const.py: LIFESTYLE_ACTIVITY and ACTIVITY_FOR_API]
    databaseAdapter[adapters/database.py]
    macrosAdapter[adapters/macros.py]
    targetFacade[facades/data_target.py]

    postLog -->|uses| factory
    undo -->|uses| factory
    getNotes -->|uses| factory
    postAct -->|uses| factory
    getAct -->|uses| factory
    getCal -->|uses| factory
    getCal -->|assembles with| caloriesBuilder
    postUser -->|uses| factory
    stats -->|uses| factory
    targets -->|uses| factory
    factory -->|creates| dataModels
    caloriesBuilder -->|creates| dataModels
    dataModels -->|uses| enums
    targets -->|delegates period| targetFacade
    targetFacade -->|calculates targets| factory
    targetFacade -->|loads user| databaseAdapter
    targetFacade -->|requests macros| macrosAdapter
    targetFacade -->|uses lifestyle thresholds| constants
    macrosAdapter -->|uses activity mapping| constants
    macrosAdapter -->|urllib| macrosApi[Macros API]

    postLog --> databaseAdapter
    undo --> databaseAdapter
    getNotes --> databaseAdapter
    getCal --> databaseAdapter
    postAct --> databaseAdapter
    getAct --> databaseAdapter
    postUser --> databaseAdapter
    targets --> databaseAdapter
    factory --> databaseAdapter
    databaseAdapter --> localJson[Local JSON files]

    getAct ~~~ postAct
    postAct ~~~ postLog
    postLog ~~~ undo
    undo ~~~ getNotes
    getNotes ~~~ getCal
    getCal ~~~ postUser
    postUser ~~~ stats
    stats ~~~ targets
```

Every API handler is wrapped by `request_log` from
`decorators/request_log.py`. The decorator records request count and path in the
`Requests` singleton before calling the handler, then records elapsed time even
if the handler raises an exception. `GET /stats` reads the same singleton; its
`last_seconds` value reflects the previous request because the current request
is timed after the handler returns.

## What it does

Ten activities in `data/activities.json` each have calories burned per 60 minutes. A logged session stores the activity name, the minutes, and the time in `data/logs.json`. Burned calories are `round(calories_per_60_min * minutes / 60)` and are calculated when needed, not stored on the log.

`data/user.json` holds one profile: age, gender, weight, height, and a goal of `lose`, `maintain`, or `gain`. Saving again replaces that profile.

`GET /targets` delegates the requested period to the data-target facade. The facade validates the period and saved profile, sums the calories burned in that period, scales the total to a week (a day is multiplied by 7, a month by 7/30), and chooses the lifestyle whose minimum the user has reached. It then asks the macros adapter for daily targets. Missing or invalid input remains a 400 response; macros service failures become a 502 response.

The database adapter is the app's boundary around its local JSON-file storage. Record factories and the data-target facade use it to load JSON, and route handlers use it to save changes.

| Lifestyle in this app | Value sent to the calculator |
|---|---|
| not active | sedentary |
| little activity | lightly_active |
| moderate | moderately_active |
| active | very_active |
| very active | extra_active |

The sample sessions in `data/logs.json` are dated around 10 October 2026. A short workout week stays under every lifestyle minimum, so the diet call uses `not active`.

## Setup

Use Python 3.9 or newer. Run these commands from the project root. The JSON paths are relative to that directory.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
py -3.15 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

`requirements.txt` installs Flask, which runs the app, and Ruff, which checks and formats the Python files. The app listens on `http://127.0.0.1:5000`. On macOS, port 5000 is sometimes taken by AirPlay. If startup fails, change the port at the bottom of `app.py`.

In Cursor or VS Code, saving a Python file formats it and applies Ruff fixes. That behavior comes from `.vscode/settings.json`. Install the Ruff extension (`charliermarsh.ruff`) if the editor does not format on save. The rules are in `pyproject.toml`: line length 88, and the `E`, `F`, and `I` checks. `test_e2e.py` is allowed to import `app` after it changes directory.

From the activated virtual environment you can run the same checks by hand:

```bash
ruff check .
ruff format .
```

## Requests

On macOS and Linux, use the commands in each first block. On Windows, open PowerShell and use the second block. PowerShell names `curl` something else, so the Windows commands call `curl.exe`.

Save a profile.

macOS and Linux:

```bash
curl -X POST 'http://127.0.0.1:5000/user?age=28&gender=male&weight_kg=80&height_cm=178&goal=maintain'
```

Windows (PowerShell):

```powershell
curl.exe -X POST "http://127.0.0.1:5000/user?age=28&gender=male&weight_kg=80&height_cm=178&goal=maintain"
```

List activities.

macOS and Linux:

```bash
curl http://127.0.0.1:5000/activities
```

Windows (PowerShell):

```powershell
curl.exe http://127.0.0.1:5000/activities
```

Add an activity.

macOS and Linux:

```bash
curl -X POST http://127.0.0.1:5000/activities \
  -H 'Content-Type: application/json' \
  -d '{"name": "boxing", "calories_per_60_min": 540}'
```

Windows (PowerShell):

```powershell
curl.exe -X POST http://127.0.0.1:5000/activities `
  -H "Content-Type: application/json" `
  -d '{"name": "boxing", "calories_per_60_min": 540}'
```

Log a session.

macOS and Linux:

```bash
curl -X POST http://127.0.0.1:5000/log \
  -H 'Content-Type: application/json' \
  -d '{"type": "running", "minutes": 30}'
```

Windows (PowerShell):

```powershell
curl.exe -X POST http://127.0.0.1:5000/log `
  -H "Content-Type: application/json" `
  -d '{"type": "running", "minutes": 30}'
```

Read notices.

macOS and Linux:

```bash
curl http://127.0.0.1:5000/notices
```

Windows (PowerShell):

```powershell
curl.exe http://127.0.0.1:5000/notices
```

Undo the last log.

macOS and Linux:

```bash
curl -X POST http://127.0.0.1:5000/log/undo
```

Windows (PowerShell):

```powershell
curl.exe -X POST http://127.0.0.1:5000/log/undo
```

Calories burned in the last day, week, or month.

macOS and Linux:

```bash
curl 'http://127.0.0.1:5000/calories?period=day'
```

Windows (PowerShell):

```powershell
curl.exe "http://127.0.0.1:5000/calories?period=day"
```

macOS and Linux:

```bash
curl 'http://127.0.0.1:5000/calories?period=week'
```

Windows (PowerShell):

```powershell
curl.exe "http://127.0.0.1:5000/calories?period=week"
```

macOS and Linux:

```bash
curl 'http://127.0.0.1:5000/calories?period=month'
```

Windows (PowerShell):

```powershell
curl.exe "http://127.0.0.1:5000/calories?period=month"
```

Daily diet targets for the same periods. A profile must already be saved.

macOS and Linux:

```bash
curl 'http://127.0.0.1:5000/targets?period=day'
```

Windows (PowerShell):

```powershell
curl.exe "http://127.0.0.1:5000/targets?period=day"
```

macOS and Linux:

```bash
curl 'http://127.0.0.1:5000/targets?period=week'
```

Windows (PowerShell):

```powershell
curl.exe "http://127.0.0.1:5000/targets?period=week"
```

macOS and Linux:

```bash
curl 'http://127.0.0.1:5000/targets?period=month'
```

Windows (PowerShell):

```powershell
curl.exe "http://127.0.0.1:5000/targets?period=month"
```

Request counter.

macOS and Linux:

```bash
curl http://127.0.0.1:5000/stats
```

Windows (PowerShell):

```powershell
curl.exe http://127.0.0.1:5000/stats
```

## Test

The end-to-end test calls every endpoint, including invalid input, calorie windows, notices, undo, and diet targets from the live macros service. It restores the sample JSON files afterward.

```bash
source .venv/bin/activate
python -m unittest test_e2e.py -v
```
