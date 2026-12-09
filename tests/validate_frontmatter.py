#!/usr/bin/env python3
"""Validate rental-page fixture front matter against the canonical JSON Schema."""
import datetime
import pathlib
import re
import sys

import yaml
from jsonschema import Draft202012Validator, FormatChecker

schema_path = pathlib.Path(sys.argv[1])
content_root = pathlib.Path(sys.argv[2])
schema = yaml.safe_load(schema_path.read_text(encoding="utf-8"))
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema, format_checker=FormatChecker())


def normalize_dates(value):
    # PyYAML parses unquoted ISO dates as datetime.date; JSON Schema expects strings.
    if isinstance(value, (datetime.datetime, datetime.date)):
        return value.isoformat()
    if isinstance(value, dict):
        return {key: normalize_dates(item) for key, item in value.items()}
    if isinstance(value, list):
        return [normalize_dates(item) for item in value]
    return value


def read_front_matter(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\\s*\\n(.*?)\\n---(?:\\s|$)", text, flags=re.DOTALL)
    if not match:
        raise ValueError("missing YAML front matter")
    data = yaml.safe_load(match.group(1)) or {}
    if not isinstance(data, dict):
        raise ValueError("front matter must be a YAML mapping")
    return normalize_dates(data)


# The building fixture is a building entity, not a rental-page record.
fixtures = sorted(
    path for path in content_root.glob("*/index.md")
    if path.parent.name != "building"
)
if not fixtures:
    raise SystemExit(f"No rental fixtures found under {content_root}")

errors = []
for path in fixtures:
    try:
        instance = read_front_matter(path)
    except (ValueError, yaml.YAMLError) as error:
        errors.append(f"{path}: {error}")
        continue

    for error in sorted(validator.iter_errors(instance), key=lambda item: list(item.absolute_path)):
        field = ".".join(str(part) for part in error.absolute_path) or "<front matter>"
        errors.append(f"{path}: {field}: {error.message}")

if errors:
    print("Rental front matter schema validation failed:")
    for error in errors:
        print(f" - {error}")
    raise SystemExit(1)

print(f"Rental front matter schema validation passed ({len(fixtures)} fixtures).")
