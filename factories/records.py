import json
from typing import Any, Dict, List, Union

from models.data import (
    ActivityLogged,
    ActivityRecord,
    ActivityRequest,
    ActivityResponse,
    CaloriesLog,
    ErrorResponse,
    LogRequest,
    LogResponse,
    LogRow,
    MacrosQuery,
    PeriodRequest,
    RequestStatsResponse,
    TargetsResponse,
    UserProfileResponse,
    UserRecord,
    UserRequest,
    WeeklyGoalReached,
)


def addict(instance: Any) -> Dict[str, Any]:
    if hasattr(instance, "to_dict"):
        return instance.to_dict()
    if isinstance(instance, dict):
        return dict(instance)
    raise TypeError("model must provide to_dict")


def burned_calories(
    calories_per_60_min: Union[int, float],
    minutes: Union[int, float],
) -> int:
    return int(round(calories_per_60_min * minutes / 60))


def create_log_request(activity_type: Any, minutes: Any = None) -> LogRequest:
    if isinstance(activity_type, dict):
        minutes = activity_type.get("minutes")
        activity_type = activity_type.get("type")
    return LogRequest(type=activity_type, minutes=minutes)


def create_activity_request(
    name: Any,
    calories_per_60_min: Any = None,
) -> ActivityRequest:
    if isinstance(name, dict):
        calories_per_60_min = name.get("calories_per_60_min")
        name = name.get("name")
    return ActivityRequest(name=name, calories_per_60_min=calories_per_60_min)


def create_period_request(period: Any) -> PeriodRequest:
    if isinstance(period, dict):
        period = period.get("period")
    return PeriodRequest(period=period)


def create_user_request(
    age: Any,
    gender: Any = None,
    weight_kg: Any = None,
    height_cm: Any = None,
    goal: Any = None,
) -> UserRequest:
    if isinstance(age, dict):
        data = age
        gender = data.get("gender")
        weight_kg = data.get("weight_kg")
        height_cm = data.get("height_cm")
        goal = data.get("goal")
        age = data.get("age")
    return UserRequest(
        age=age,
        gender=gender,
        weight_kg=weight_kg,
        height_cm=height_cm,
        goal=goal,
    )


def create_log_row(activity_type: str, minutes: Any, logged_at: str) -> LogRow:
    return LogRow(
        activity_type,
        minutes=minutes,
        logged_at=logged_at,
    )


def create_log_records() -> List[LogRow]:
    try:
        with open("data/logs.json", "r") as logs_file:
            rows = json.loads(logs_file.read())
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []
    return [
        create_log_row(row["type"], row["minutes"], row["logged_at"]) for row in rows
    ]


def create_activity_record(name: str, calories_per_60_min: Any) -> ActivityRecord:
    return ActivityRecord(name=name, calories_per_60_min=calories_per_60_min)


def create_activity_records() -> List[ActivityRecord]:
    try:
        with open("data/activities.json", "r") as activities_file:
            rows = json.loads(activities_file.read())
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []
    return [
        create_activity_record(row["name"], row["calories_per_60_min"])
        for row in rows
    ]


def create_notice_records() -> List[Union[ActivityLogged, WeeklyGoalReached]]:
    try:
        with open("data/notices.json", "r") as notices_file:
            rows = json.loads(notices_file.read())
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []

    result = []
    for row in rows:
        if row.get("event") == "activity_logged":
            result.append(
                create_activity_logged(
                    row["type"], row["minutes"], row["calories"], row["at"]
                )
            )
        elif row.get("event") == "weekly_goal_reached":
            result.append(
                WeeklyGoalReached(
                    event="weekly_goal_reached",
                    calories=row["calories"],
                    goal=row["goal"],
                    at=row["at"],
                )
            )
    return result


def create_user_records() -> List[UserRecord]:
    try:
        with open("data/user.json", "r") as user_file:
            row = json.loads(user_file.read())
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []
    if not isinstance(row, dict):
        return []
    return [
        UserRecord(
            age=row["age"],
            gender=row["gender"],
            weight_kg=row["weight_kg"],
            height_cm=row["height_cm"],
            goal=row["goal"],
        )
    ]


def create_activity_logged(
    activity_type: str,
    minutes: Any,
    calories: int,
    at: str,
) -> ActivityLogged:
    return ActivityLogged(
        event="activity_logged",
        type=activity_type,
        minutes=minutes,
        calories=calories,
        at=at,
    )


def create_weekly_goal_reached(calories: int, at: str) -> WeeklyGoalReached:
    return WeeklyGoalReached(
        event="weekly_goal_reached",
        calories=calories,
        goal=500,
        at=at,
    )


def create_log_response(
    entry: Union[LogRow, Dict[str, Any]],
    calories: int,
    weekly_calories: int,
    weekly_goal: int = 500,
) -> LogResponse:
    data = addict(entry) if isinstance(entry, LogRow) else dict(entry)
    return LogResponse(
        type=data["type"],
        minutes=data["minutes"],
        calories=calories,
        logged_at=data["logged_at"],
        weekly_calories=weekly_calories,
        weekly_goal=weekly_goal,
        goal_reached=weekly_calories >= weekly_goal,
    )


def create_activity_response(
    name: str,
    calories_per_60_min: Any,
) -> ActivityResponse:
    return ActivityResponse(
        name=name,
        calories_per_60_min=calories_per_60_min,
    )


def create_calories_log(
    activity_type: str,
    minutes: Any,
    logged_at: str,
    calories: int,
) -> CaloriesLog:
    return CaloriesLog(
        type=activity_type,
        minutes=minutes,
        logged_at=logged_at,
        calories=calories,
    )


def create_user_profile_response(
    age: Any,
    gender: str,
    weight_kg: Any,
    height_cm: Any,
    goal: str,
) -> UserProfileResponse:
    return UserProfileResponse(
        age=age,
        gender=gender,
        weight_kg=weight_kg,
        height_cm=height_cm,
        goal=goal,
    )


def create_targets_response(
    period: str,
    calories_burned: int,
    weekly_calories: int,
    activity_level: str,
    activity: str,
    daily_targets: Any,
    bmr: Any,
    tdee: Any,
) -> TargetsResponse:
    return TargetsResponse(
        period=period,
        calories_burned=calories_burned,
        weekly_calories=weekly_calories,
        activity_level=activity_level,
        activity=activity,
        daily_targets=daily_targets,
        bmr=bmr,
        tdee=tdee,
    )


def create_request_stats_response(
    count: Any,
    last_path: Any = None,
    last_seconds: Any = None,
) -> RequestStatsResponse:
    if hasattr(count, "count"):
        singleton = count
        count = singleton.count
        last_path = singleton.last_path
        last_seconds = singleton.last_seconds
    return RequestStatsResponse(
        count=count,
        last_path=last_path,
        last_seconds=last_seconds,
    )


def create_error(error: str) -> ErrorResponse:
    return ErrorResponse(error=error)


def create_macros_query(
    age: Any,
    gender: str,
    weight_kg: Any,
    height_cm: Any,
    activity: str,
    goal: str,
) -> MacrosQuery:
    return MacrosQuery(
        age=age,
        gender=gender,
        weight_kg=weight_kg,
        height_cm=height_cm,
        activity=activity,
        goal=goal,
    )


__all__ = [
    "addict",
    "burned_calories",
    "create_activity_logged",
    "create_activity_record",
    "create_activity_records",
    "create_activity_request",
    "create_activity_response",
    "create_calories_log",
    "create_error",
    "create_log_records",
    "create_log_request",
    "create_log_response",
    "create_log_row",
    "create_macros_query",
    "create_notice_records",
    "create_period_request",
    "create_request_stats_response",
    "create_targets_response",
    "create_user_profile_response",
    "create_user_records",
    "create_user_request",
    "create_weekly_goal_reached",
]
