
import json
from pathlib import Path

from jsonschema import Draft202012Validator


SCHEMA_PATH = (
    Path(__file__).resolve().parents[2]
    / "schemas"
    / "design_schema_v1.json"
)


def load_schema():
    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def validate_design_json(data: dict) -> None:
    schema = load_schema()

    validator = Draft202012Validator(schema)
    errors = sorted(
        validator.iter_errors(data),
        key=lambda error: list(error.absolute_path)
    )

    if errors:
        messages = [
            f"{'/'.join(map(str, error.absolute_path))}: {error.message}"
            for error in errors
        ]
        raise ValueError(
            "Design JSON validation failed:\n" + "\n".join(messages)
        )
