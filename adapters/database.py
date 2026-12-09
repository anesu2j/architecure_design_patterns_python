import json
import os
from typing import Any


class DatabaseAdapter:
    def read_json(self, filename: str, default: Any) -> Any:
        try:
            path = os.path.join("data", filename)
            with open(path, "r", encoding="utf-8") as data_file:
                return json.loads(data_file.read())
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return default

    def write_json(self, filename: str, data: Any) -> None:
        with open(os.path.join("data", filename), "w", encoding="utf-8") as data_file:
            json.dump(data, data_file, indent=2)


database = DatabaseAdapter()
