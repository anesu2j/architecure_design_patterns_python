from datetime import datetime
from typing import Any, Iterable, Optional

from factories.records import create_calories_log
from models.data import CaloriesLog, CaloriesResponse


class CaloriesResponseBuilder:
    def __init__(self) -> None:
        self.period: Optional[str] = None
        self.window_from: Optional[str] = None
        self.window_to: Optional[str] = None
        self.total_calories = 0
        self.count = 0
        self.logs: list[CaloriesLog] = []

    def set_window(self, start: Any, end: Any) -> "CaloriesResponseBuilder":
        self.window_from = self._format(start)
        self.window_to = self._format(end)
        return self

    def set_period(self, period: str) -> "CaloriesResponseBuilder":
        self.period = period
        return self

    def add_totals(
        self,
        total_calories: int,
        target_value: int = None,
        count: int = None,
    ) -> "CaloriesResponseBuilder":
        self.total_calories = total_calories
        if count is not None:
            self.count = count
        elif target_value is not None:
            self.count = target_value
        return self

    def add_logs(
        self,
        logs: Iterable[Any],
    ) -> "CaloriesResponseBuilder":
        for row in logs:
            if isinstance(row, CaloriesLog):
                self.logs.append(row)
            elif isinstance(row, dict):
                self.logs.append(
                    create_calories_log(
                        row["type"],
                        row["minutes"],
                        row["logged_at"],
                        row["calories"],
                    )
                )
        return self

    def get_window(self) -> tuple[str, str]:
        if self.window_from is None or self.window_to is None:
            raise ValueError("window is not set")
        return self.window_from, self.window_to

    def get_result(self) -> CaloriesResponse:
        if self.period is None:
            raise ValueError("period is not set")
        window_from, window_to = self.get_window()
        return CaloriesResponse(
            period=self.period,
            window_from=window_from,
            to=window_to,
            total_calories=self.total_calories,
            count=self.count,
            logs=self.logs,
        )

    @staticmethod
    def _format(value: Any) -> str:
        if isinstance(value, datetime):
            return value.strftime("%Y-%m-%dT%H:%M:%S")
        if hasattr(value, "strftime"):
            return value.strftime("%Y-%m-%dT%H:%M:%S")
        if isinstance(value, str):
            return value
        return str(value)
