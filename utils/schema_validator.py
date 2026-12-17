import json
from pathlib import Path

from jsonschema import Draft7Validator

SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schemas"


def load_schema(name):
    with open(SCHEMA_DIR / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)


def validate_schema(instance, name):
    """Kiểm tra instance theo schemas/<name>.json. Thông báo lỗi chỉ nêu vị trí trường và
    luật bị vi phạm, KHÔNG in giá trị thực tế (tránh lộ dữ liệu khách / token)."""
    validator = Draft7Validator(load_schema(name))
    problems = []
    for error in sorted(validator.iter_errors(instance), key=lambda e: list(e.absolute_path)):
        where = "/".join(str(p) for p in error.absolute_path) or "<gốc>"
        rule = error.validator_value if error.validator in ("type", "required", "enum") else error.validator
        problems.append(f"{where}: vi phạm '{error.validator}' ({rule})")
    if problems:
        raise AssertionError(f"Response không khớp schema '{name}':\n  " + "\n  ".join(problems[:10]))
