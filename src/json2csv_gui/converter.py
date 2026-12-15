import csv
import io
import json
from pathlib import Path
from typing import Any


def flatten(record: dict[str, Any], prefix: str = "") -> dict[str, Any]:
    columns: dict[str, Any] = {}
    for key, value in record.items():
        # Escape dots and backslashes so literal keys cannot collide with paths.
        name = prefix + key.replace("\\", "\\\\").replace(".", "\\.")
        if isinstance(value, dict) and value:
            columns.update(flatten(value, name + "."))
        elif isinstance(value, (dict, list)):
            columns[name] = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
        elif isinstance(value, bool):
            columns[name] = str(value).lower()
        else:
            columns[name] = value
    return columns


def load_rows(
    source: Path, *, encoding: str = "utf-8-sig", records_key: str = ""
) -> list[dict[str, Any]]:
    with source.open(encoding=encoding) as stream:
        data = json.load(stream)
    if records_key:
        if not isinstance(data, dict) or not isinstance(data.get(records_key), list):
            raise ValueError(f"Expected a list under the top-level key {records_key!r}.")
        data = data[records_key]
    elif isinstance(data, dict):
        data = [data]
    if not isinstance(data, list) or not data or not all(
        isinstance(record, dict) for record in data
    ):
        raise ValueError("Expected a JSON object or a non-empty array of objects.")
    rows = [flatten(record) for record in data]
    if not any(rows):
        raise ValueError("The input contains no columns.")
    return rows


def column_names(rows: list[dict[str, Any]]) -> list[str]:
    return list(dict.fromkeys(key for row in rows for key in row))


def render_csv(
    rows: list[dict[str, Any]], *, delimiter: str = ",", limit: int | None = None
) -> str:
    if len(delimiter) != 1 or delimiter in '\r\n\x00"':
        raise ValueError("Choose a single delimiter other than a quote, newline or NUL.")
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=column_names(rows), delimiter=delimiter)
    writer.writeheader()
    writer.writerows(rows[:limit])
    return output.getvalue()
