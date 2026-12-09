import math
from datetime import datetime, timedelta
from typing import Optional

from adapters.database import DatabaseAdapter, database
from adapters.macros import MacrosAdapter, MacrosAdapterError, macros_adapter
from factories.records import (
    addict,
    burned_calories,
    create_activity_records,
    create_log_records,
    create_targets_response,
)
from models.const import LIFESTYLE_ACTIVITY
from models.data import TargetsResponse, UserRecord
from models.enums import ActivityLevel


class DataTargetFacadeError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class DataTargetFacade:
    _instance: Optional["DataTargetFacade"] = None
    _macros_adapter: MacrosAdapter
    _database_adapter: DatabaseAdapter

    def __new__(cls) -> "DataTargetFacade":
        if cls._instance is None:
            instance = super().__new__(cls)
            instance._macros_adapter = macros_adapter
            instance._database_adapter = database
            cls._instance = instance
        return cls._instance

    @classmethod
    def get_instance(cls) -> "DataTargetFacade":
        return cls()

    def get_daily_targets(self, period: Optional[str]) -> TargetsResponse:
        if period not in ("day", "week", "month"):
            raise DataTargetFacadeError("period must be day, week or month")

        now = datetime.now()
        if period == "day":
            start = now - timedelta(days=1)
        elif period == "week":
            start = now - timedelta(days=7)
        else:
            start = now - timedelta(days=30)

        profile = self._get_profile()
        logs = create_log_records()
        activities = create_activity_records()

        total = 0
        for item in logs:
            when = datetime.strptime(item.logged_at, "%Y-%m-%dT%H:%M:%S")
            if when < start or when > now:
                continue

            per_hour = next(
                (
                    row.calories_per_60_min
                    for row in activities
                    if row.name == item.type
                ),
                None,
            )
            if per_hour is None:
                print("skipping unknown activity", item.type)
                continue

            total += burned_calories(per_hour, item.minutes)

        if period == "day":
            weekly_calories = total * 7
        elif period == "week":
            weekly_calories = total
        else:
            weekly_calories = int(round(total * 7 / 30))

        level = ActivityLevel.NOT_ACTIVE
        for candidate in ActivityLevel:
            band = LIFESTYLE_ACTIVITY[candidate.value][profile.gender]
            if weekly_calories >= band["min_calories_per_week"]:
                level = candidate

        try:
            macros = self._macros_adapter.get_daily_targets(
                addict(profile), level.value
            )
        except MacrosAdapterError as error:
            raise DataTargetFacadeError(error.message, error.status_code) from error

        return create_targets_response(
            period,
            total,
            weekly_calories,
            level.value,
            macros.activity,
            macros.daily_targets,
            macros.bmr,
            macros.tdee,
        )

    def _get_profile(self) -> UserRecord:
        saved = self._database_adapter.read_json("user.json", None)
        if not isinstance(saved, dict):
            raise DataTargetFacadeError("user is not saved")

        required_fields = ("age", "gender", "weight_kg", "height_cm", "goal")
        if any(field not in saved for field in required_fields):
            raise DataTargetFacadeError("saved user is missing details")

        gender = saved["gender"]
        if gender not in ("male", "female"):
            raise DataTargetFacadeError("saved user gender is not supported")

        for field in ("age", "weight_kg", "height_cm"):
            value = saved[field]
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or value <= 0
                or (isinstance(value, float) and not math.isfinite(value))
            ):
                raise DataTargetFacadeError("saved user details are invalid")

        goal = saved["goal"]
        if goal not in ("lose", "maintain", "gain"):
            raise DataTargetFacadeError("saved user details are invalid")

        return UserRecord(
            age=saved["age"],
            gender=gender,
            weight_kg=saved["weight_kg"],
            height_cm=saved["height_cm"],
            goal=goal,
        )
