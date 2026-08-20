import os
import json
from jsonschema import Draft7Validator, exceptions

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
SCHEMAS_DIR = os.path.join(PROJECT_DIR, "schemas")

def load_event_schema(event_type):
    
    filename= f"{event_type}.json"
    filepath=os.path.join(SCHEMAS_DIR, filename)

    if not os.path.exists(filepath):
        raise FileNotFoundError(f"No schema file found for the event type")

    with open(filepath, "r") as f:
        return json.load(f)

def validate_event(event):
    event_type = event.get("event_type")
    if not event_type:
        return False, "Missing top-level event field.Cannot resolve schema"

    try:
        schema= load_event_schema(event_type)
    except FileNotFoundError as e:
        return False, str(e)
    except json.JSONDecodeError:
        return False, "The schema for {event_type} has malformed JSON"

    validator = Draft7Validator(schema)
    errors = sorted(validator.iter_errors(event), key=lambda e: e.path)

    if errors:
        first_error = errors[0]
        field_path = "->".join([str(p) for p in first_error.path])if first_error.path else "root"
        error_msg= f"Validation failed at [{field_path}]: {first_error.message}"
        return False, error_msg
    return True, None

