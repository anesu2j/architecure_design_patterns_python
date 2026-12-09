LIFESTYLE_ACTIVITY = {
    "not active": {
        "male": {"min_calories_per_week": 13461, "max_calories_per_week": 18151},
        "female": {"min_calories_per_week": 10955, "max_calories_per_week": 14105},
    },
    "little activity": {
        "male": {"min_calories_per_week": 14791, "max_calories_per_week": 19572},
        "female": {"min_calories_per_week": 12019, "max_calories_per_week": 15218},
    },
    "moderate": {
        "male": {"min_calories_per_week": 15400, "max_calories_per_week": 19600},
        "female": {"min_calories_per_week": 12600, "max_calories_per_week": 15400},
    },
    "active": {
        "male": {"min_calories_per_week": 16079, "max_calories_per_week": 20804},
        "female": {"min_calories_per_week": 12978, "max_calories_per_week": 16170},
    },
    "very active": {
        "male": {"min_calories_per_week": 17745, "max_calories_per_week": 22883},
        "female": {"min_calories_per_week": 14455, "max_calories_per_week": 17752},
    },
}

ACTIVITY_FOR_API = {
    "not active": "sedentary",
    "little activity": "lightly_active",
    "moderate": "moderately_active",
    "active": "very_active",
    "very active": "extra_active",
}

WEEKLY_GOAL = 500
