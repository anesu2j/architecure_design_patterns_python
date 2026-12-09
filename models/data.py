from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any, Dict, List, Optional, Union

Number = Union[int, float]


def _value(value: Any) -> Any:
    return value.value if isinstance(value, Enum) else value


def _dict(instance: Any) -> Dict[str, Any]:
    return {key: _value(value) for key, value in asdict(instance).items()}


@dataclass
class LogRequest:
    type: str
    minutes: Number

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LogRequest":
        return cls(type=data["type"], minutes=data["minutes"])

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)


@dataclass
class LogRow:
    type: str
    minutes: Number
    logged_at: str

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)


@dataclass
class LogResponse:
    type: str
    minutes: Number
    calories: int
    logged_at: str
    weekly_calories: int
    weekly_goal: int
    goal_reached: bool

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)




@dataclass
class ActivityRequest:
    name: str
    calories_per_60_min: Number

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ActivityRequest":
        return cls(
            name=data["name"],
            calories_per_60_min=data["calories_per_60_min"],
        )

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)


@dataclass
class ActivityRecord:
    name: str
    calories_per_60_min: Number

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)


@dataclass
class ActivityResponse:
    name: str
    calories_per_60_min: Number

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)


@dataclass
class ActivityLogged:
    event: str
    type: str
    minutes: Number
    calories: int
    at: str

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)


@dataclass
class WeeklyGoalReached:
    event: str
    calories: int
    goal: int
    at: str

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)


@dataclass
class RequestStatsResponse:
    count: int
    last_path: Optional[str]
    last_seconds: Optional[float]

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)


@dataclass
class PeriodRequest:
    period: str

    @classmethod
    def from_request_args(cls, args: Any) -> "PeriodRequest":
        return cls(period=args.get("period"))

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)


@dataclass
class CaloriesLog:
    type: str
    minutes: Number
    logged_at: str
    calories: int

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)


@dataclass
class CaloriesResponse:
    period: str
    window_from: str
    to: str
    total_calories: int
    count: int
    logs: List[CaloriesLog]

    def to_dict(self) -> Dict[str, Any]:
        result = {
            "period": _value(self.period),
            "from": self.window_from,
            "to": self.to,
            "total_calories": self.total_calories,
            "count": self.count,
            "logs": [row.to_dict() for row in self.logs],
        }
        return result


@dataclass
class UserRequest:
    age: Number
    gender: str
    weight_kg: Number
    height_cm: Number
    goal: str

    @classmethod
    def from_request_args(cls, args: Any) -> "UserRequest":
        return cls(
            age=args.get("age"),
            gender=args.get("gender"),
            weight_kg=args.get("weight_kg"),
            height_cm=args.get("height_cm"),
            goal=args.get("goal"),
        )

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)


@dataclass
class UserRecord:
    age: Number
    gender: str
    weight_kg: Number
    height_cm: Number
    goal: str

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)


@dataclass
class UserProfileResponse:
    age: Number
    gender: str
    weight_kg: Number
    height_cm: Number
    goal: str

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)


@dataclass
class TargetsResponse:
    period: str
    calories_burned: int
    weekly_calories: int
    activity_level: str
    activity: str
    daily_targets: Any
    bmr: Number
    tdee: Number

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)


@dataclass
class MacroTargets:
    activity: str
    bmr: Number
    tdee: Number
    daily_targets: Any


@dataclass
class ErrorResponse:
    error: str

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)


@dataclass
class MacrosQuery:
    age: Number
    gender: str
    weight_kg: Number
    height_cm: Number
    activity: str
    goal: str

    def to_dict(self) -> Dict[str, Any]:
        return _dict(self)
