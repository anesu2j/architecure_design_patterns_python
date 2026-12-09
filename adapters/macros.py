import json
import urllib.parse
import urllib.request
from typing import Any, Mapping

from factories.records import addict, create_macros_query
from models.const import ACTIVITY_FOR_API
from models.data import MacroTargets

MACROS_URL = "https://calorieapiadmin.com/api/v1/public/calc/macros"


class MacrosAdapterError(Exception):
    status_code = 502
    message = "could not load daily targets"

    def __init__(self) -> None:
        super().__init__(self.message)


class MacrosAdapter:
    def get_daily_targets(
        self, profile: Mapping[str, Any], lifestyle: str
    ) -> MacroTargets:
        activity = ACTIVITY_FOR_API[lifestyle]
        macros_query = create_macros_query(
            profile["age"],
            profile["gender"],
            profile["weight_kg"],
            profile["height_cm"],
            activity,
            profile["goal"],
        )
        query = urllib.parse.urlencode(addict(macros_query))
        url = MACROS_URL + "?" + query

        try:
            outgoing = urllib.request.Request(
                url, headers={"User-Agent": "calorie-lab/1.0"}
            )
            with urllib.request.urlopen(outgoing, timeout=10) as remote:
                payload = json.loads(remote.read().decode())
            return MacroTargets(
                activity=activity,
                bmr=payload.get("bmr"),
                tdee=payload.get("tdee"),
                daily_targets=payload.get("daily_targets"),
            )
        except Exception as error:
            print("macros api failed", error)
            raise MacrosAdapterError from error


macros_adapter = MacrosAdapter()
