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


# --- Quick Test Execution ---
if __name__ == "__main__":
    # 1. A  valid event example
    valid_sample = {
        "event_id": "8fa3c072-4d22-4a0b-991d-7ea88f98d123",
        "event_type": "transaction_authorizer_event",
        "event_timestamp": "2026-08-20T17:00:00Z",
        "producer_id": "auth-service-01",
        "target_client_id": "client-99",
        "event_payload": {
            "transaction_id": "tx-55421",
            "account_id": "acc-9876",
            "tran_amount": 150,
            "currency": "USD"
        }
    }

    # 2. An invalid event example (missing a required nested payload field, wrong type for amount)
    invalid_sample = {
        "event_id": "8fa3c072-4d22-4a0b-991d-7ea88f98d123",
        "event_type": "transaction_authorizer_event",
        "event_timestamp": "2026-08-20T17:00:00Z",
        "producer_id": "auth-service-01",
        "target_client_id": "client-99",
        "event_payload": {
            "transaction_id": "tx-55421",
            "account_id": "acc-9876",
            "tran_amount": "one hundred",  # Error: Should be an integer
            # "currency" is missing here
        }
    }
    # 3. An invalid event example (negative amount)
    invalid_sample = {
         "event_id": "8fa3c072-4d22-4a0b-991d-7ea88f98d123",
         "event_type": "transaction_authorizer_event",
         "event_timestamp": "2026-08-20T17:00:00Z",
         "producer_id": "auth-service-01",
         "target_client_id": "client-99",
         "event_payload": {
             "transaction_id": "tx-55421",
             "account_id": "acc-9876",
             "tran_amount": "-100",  # Error: Should be an integer
             # "currency" is missing here
         }
     }   


    print("--- Testing Valid Event ---")
    is_valid, error = validate_event(valid_sample)
    print(f"Passed: {is_valid}")
    print(f"Error: {error}\n")

    print("--- Testing Invalid Event ---")
    is_valid, error = validate_event(invalid_sample)
    print(f"Passed: {is_valid}")
    print(f"Error: {error}")