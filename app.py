import json
import urllib.parse
import urllib.request
from datetime import datetime, timedelta

from flask import Flask, jsonify, request

from builders.calories_response import CaloriesResponseBuilder
from decorators.request_log import request_log
from factories.records import (
    addict,
    burned_calories,
    create_activity_logged,
    create_activity_record,
    create_activity_records,
    create_activity_request,
    create_activity_response,
    create_calories_log,
    create_error,
    create_log_records,
    create_log_request,
    create_log_response,
    create_log_row,
    create_macros_query,
    create_notice_records,
    create_period_request,
    create_request_stats_response,
    create_targets_response,
    create_user_profile_response,
    create_user_records,
    create_user_request,
    create_weekly_goal_reached,
)
from models.const import ACTIVITY_FOR_API, LIFESTYLE_ACTIVITY, WEEKLY_GOAL
from singleton.requests import Requests

app = Flask(__name__)


def error_response(message, status):
    return jsonify(addict(create_error(message))), status



@app.route("/log", methods=["POST"])
@request_log
def log_activity():
    return _log_activity()


def _log_activity():
    print("got a log request")
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return error_response("body must be a json object", 400)

    activity_type = body.get("type")
    minutes = body.get("minutes")
    if activity_type is None or minutes is None:
        return error_response("type and minutes are required", 400)
    log_request = create_log_request(activity_type, minutes)
    activity_type = log_request.type
    minutes = log_request.minutes

    try:
        minutes = float(minutes)
    except (TypeError, ValueError):
        return error_response("minutes must be a number", 400)

    if minutes <= 0:
        return error_response("minutes must be greater than 0", 400)

    if minutes == int(minutes):
        minutes = int(minutes)

    activities = create_activity_records()

    found = None
    for row in activities:
        if row.name == activity_type:
            found = row
            break

    if found is None:
        return error_response("unknown activity", 400)

    calories = burned_calories(found.calories_per_60_min, minutes)
    logs = create_log_records()
    logged_at = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    entry = create_log_row(activity_type, minutes, logged_at)
    logs.append(entry)

    out = open("data/logs.json", "w")
    out.write(json.dumps([addict(row) for row in logs], indent=2))
    out.close()

    print("saved", addict(entry), "burned", calories)

    week_start = datetime.now() - timedelta(days=7)
    week_total = 0
    for item in logs:
        when = datetime.strptime(item.logged_at, "%Y-%m-%dT%H:%M:%S")
        if when < week_start or when > datetime.now():
            continue
        catalog = create_activity_records()
        per_hour = None
        for row in catalog:
            if row.name == item.type:
                per_hour = row.calories_per_60_min
                break
        if per_hour is None:
            continue
        week_total = week_total + burned_calories(per_hour, item.minutes)

    notices = create_notice_records()
    notices.append(create_activity_logged(activity_type, minutes, calories, logged_at))
    if week_total >= 500:
        notices.append(create_weekly_goal_reached(week_total, logged_at))
        print("weekly goal reached", week_total)

    notices_out = open("data/notices.json", "w")
    notices_out.write(json.dumps([addict(row) for row in notices], indent=2))
    notices_out.close()

    response = create_log_response(
        entry,
        calories=calories,
        weekly_calories=week_total,
        weekly_goal=WEEKLY_GOAL,
    )
    return jsonify(response.to_dict()), 201


@app.route("/log/undo", methods=["POST"])
@request_log
def undo_log():
    print("undo last log")
    logs = create_log_records()

    if len(logs) == 0:
        return error_response("nothing to undo", 400)

    removed = logs.pop()
    out = open("data/logs.json", "w")
    out.write(json.dumps([addict(row) for row in logs], indent=2))
    out.close()
    print("undid", removed)
    return jsonify(addict(removed)), 200


@app.route("/notices", methods=["GET"])
@request_log
def list_notices():
    print("got a notices request")
    notices = create_notice_records()
    return jsonify([addict(row) for row in notices])


@app.route("/stats", methods=["GET"])
@request_log
def stats():
    print("got a stats request")
    requests = Requests.get_instance()
    response = create_request_stats_response(
        requests.count,
        requests.last_path,
        requests.last_seconds,
    )
    return jsonify(addict(response))


@app.route("/activities", methods=["GET"])
@request_log
def list_activities():
    print("got an activities list request")
    activities = create_activity_records()
    responses = [
        create_activity_response(row.name, row.calories_per_60_min)
        for row in activities
    ]
    return jsonify([addict(row) for row in responses])


@app.route("/activities", methods=["POST"])
@request_log
def add_activity():
    return _add_activity()


def _add_activity():
    print("got an add activity request")
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return error_response("body must be a json object", 400)

    name = body.get("name")
    calories_per_60_min = body.get("calories_per_60_min")
    if name is None or calories_per_60_min is None:
        return error_response("name and calories_per_60_min are required", 400)
    activity_request = create_activity_request(name, calories_per_60_min)
    name = activity_request.name
    calories_per_60_min = activity_request.calories_per_60_min

    if not isinstance(name, str) or name.strip() == "":
        return error_response("name must be a non-empty string", 400)

    name = name.strip()

    try:
        calories_per_60_min = float(calories_per_60_min)
    except (TypeError, ValueError):
        return error_response("calories_per_60_min must be a number", 400)

    if calories_per_60_min <= 0:
        return error_response("calories_per_60_min must be greater than 0", 400)

    if calories_per_60_min == int(calories_per_60_min):
        calories_per_60_min = int(calories_per_60_min)

    activities = create_activity_records()

    for row in activities:
        if row.name == name:
            return error_response("activity already exists", 400)

    entry = create_activity_record(name, calories_per_60_min)
    activities.append(entry)

    out = open("data/activities.json", "w")
    out.write(json.dumps([addict(row) for row in activities], indent=2))
    out.close()

    print("saved activity", addict(entry))
    response = create_activity_response(name, calories_per_60_min)
    return jsonify(addict(response)), 201


@app.route("/calories", methods=["GET"])
@request_log
def calories():
    return _calories()


def _calories():
    print("got a calories request", request.args)
    period_request = create_period_request(request.args.get("period"))
    period = period_request.period
    now = datetime.now()

    if period == "day":
        start = now - timedelta(days=1)
    elif period == "week":
        start = now - timedelta(days=7)
    elif period == "month":
        start = now - timedelta(days=30)
    else:
        return error_response("period must be day, week or month", 400)

    logs = create_log_records()
    activities = create_activity_records()

    total = 0
    matched = []
    for item in logs:
        when = datetime.strptime(item.logged_at, "%Y-%m-%dT%H:%M:%S")
        if when < start or when > now:
            continue

        per_hour = None
        for row in activities:
            if row.name == item.type:
                per_hour = row.calories_per_60_min
                break

        if per_hour is None:
            print("skipping unknown activity", item.type)
            continue

        burned = burned_calories(per_hour, item.minutes)
        total = total + burned
        matched.append(
            create_calories_log(
                item.type,
                item.minutes,
                item.logged_at,
                burned,
            )
        )

    builder = CaloriesResponseBuilder()
    builder.set_period(period)
    builder.set_window(start, now)
    builder.add_totals(total, len(matched))
    builder.add_logs(matched)
    return jsonify(builder.get_result().to_dict())


@app.route("/user", methods=["POST"])
@request_log
def save_user():
    return _save_user()


def _save_user():
    print("got a save user request", request.args)
    user_request = create_user_request(
        request.args.get("age"),
        request.args.get("gender"),
        request.args.get("weight_kg"),
        request.args.get("height_cm"),
        request.args.get("goal"),
    )
    age = user_request.age
    gender = user_request.gender
    weight_kg = user_request.weight_kg
    height_cm = user_request.height_cm
    goal = user_request.goal

    if (
        age is None
        or gender is None
        or weight_kg is None
        or height_cm is None
        or goal is None
    ):
        return error_response(
            "age, gender, weight_kg, height_cm and goal are required", 400
        )

    try:
        age = float(age)
        weight_kg = float(weight_kg)
        height_cm = float(height_cm)
    except (TypeError, ValueError):
        return error_response("age, weight_kg and height_cm must be numbers", 400)

    if age <= 0 or weight_kg <= 0 or height_cm <= 0:
        return error_response(
            "age, weight_kg and height_cm must be greater than 0", 400
        )

    if age == int(age):
        age = int(age)
    if weight_kg == int(weight_kg):
        weight_kg = int(weight_kg)
    if height_cm == int(height_cm):
        height_cm = int(height_cm)

    gender = gender.strip().lower()
    if gender not in ("male", "female"):
        return error_response("gender must be male or female", 400)

    goal = goal.strip().lower()
    if goal not in ("lose", "maintain", "gain"):
        return error_response("goal must be lose, maintain or gain", 400)

    saved = create_user_request(age, gender, weight_kg, height_cm, goal)

    out = open("data/user.json", "w")
    out.write(json.dumps(addict(saved), indent=2))
    out.close()

    print("saved user", addict(saved))
    response = create_user_profile_response(
        saved.age,
        saved.gender,
        saved.weight_kg,
        saved.height_cm,
        saved.goal,
    )
    return jsonify(addict(response)), 200


@app.route("/targets", methods=["GET"])
@request_log
def daily_targets():
    return _daily_targets()


def _daily_targets():
    print("got a targets request", request.args)
    period_request = create_period_request(request.args.get("period"))
    period = period_request.period
    now = datetime.now()

    if period == "day":
        start = now - timedelta(days=1)
    elif period == "week":
        start = now - timedelta(days=7)
    elif period == "month":
        start = now - timedelta(days=30)
    else:
        return error_response("period must be day, week or month", 400)

    user_records = create_user_records()
    if not user_records:
        return error_response("user is not saved", 400)
    user_record = user_records[0]
    user = addict(user_record)

    if (
        "age" not in user
        or "gender" not in user
        or "weight_kg" not in user
        or "height_cm" not in user
        or "goal" not in user
    ):
        return error_response("saved user is missing details", 400)

    gender = user["gender"]
    if gender not in ("male", "female"):
        return error_response("saved user gender is not supported", 400)

    logs = create_log_records()
    activities = create_activity_records()

    total = 0
    for item in logs:
        when = datetime.strptime(item.logged_at, "%Y-%m-%dT%H:%M:%S")
        if when < start or when > now:
            continue

        per_hour = None
        for row in activities:
            if row.name == item.type:
                per_hour = row.calories_per_60_min
                break

        if per_hour is None:
            print("skipping unknown activity", item.type)
            continue

        burned = burned_calories(per_hour, item.minutes)
        total = total + burned

    if period == "day":
        weekly_calories = total * 7
    elif period == "week":
        weekly_calories = total
    else:
        weekly_calories = int(round(total * 7 / 30))

    level = "not active"
    for name in ("not active", "little activity", "moderate", "active", "very active"):
        band = LIFESTYLE_ACTIVITY[name][gender]
        if weekly_calories >= band["min_calories_per_week"]:
            level = name

    api_activity = ACTIVITY_FOR_API[level]
    macros_query = create_macros_query(
        user["age"],
        gender,
        user["weight_kg"],
        user["height_cm"],
        api_activity,
        user["goal"],
    )
    query = urllib.parse.urlencode(addict(macros_query))
    url = "https://calorieapiadmin.com/api/v1/public/calc/macros?" + query
    print("calling", url)

    try:
        outgoing = urllib.request.Request(
            url, headers={"User-Agent": "calorie-lab/1.0"}
        )
        remote = urllib.request.urlopen(outgoing, timeout=10)
        payload = json.loads(remote.read().decode())
        remote.close()
    except Exception as err:
        print("macros api failed", err)
        return error_response("could not load daily targets", 502)

    response = create_targets_response(
        period,
        total,
        weekly_calories,
        level,
        api_activity,
        payload.get("daily_targets"),
        payload.get("bmr"),
        payload.get("tdee"),
    )
    return jsonify(addict(response))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
