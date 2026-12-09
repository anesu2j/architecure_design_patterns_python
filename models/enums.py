from enum import Enum


class Period(str, Enum):
    DAY = "day"
    WEEK = "week"
    MONTH = "month"


class Gender(str, Enum):
    MALE = "male"
    FEMALE = "female"


class Goal(str, Enum):
    LOSE = "lose"
    MAINTAIN = "maintain"
    GAIN = "gain"


class NoticeEvent(str, Enum):
    ACTIVITY_LOGGED = "activity_logged"
    WEEKLY_GOAL_REACHED = "weekly_goal_reached"


class ActivityLevel(str, Enum):
    NOT_ACTIVE = "not active"
    LITTLE_ACTIVITY = "little activity"
    MODERATE = "moderate"
    ACTIVE = "active"
    VERY_ACTIVE = "very active"


class ApiActivity(str, Enum):
    SEDENTARY = "sedentary"
    LIGHTLY_ACTIVE = "lightly_active"
    MODERATELY_ACTIVE = "moderately_active"
    VERY_ACTIVE = "very_active"
    EXTRA_ACTIVE = "extra_active"


# Descriptive aliases keep imports natural for callers.
PeriodName = Period
GenderName = Gender
GoalName = Goal
PeriodEnum = Period
GenderEnum = Gender
GoalEnum = Goal
NoticeEventEnum = NoticeEvent
ActivityLevelEnum = ActivityLevel
