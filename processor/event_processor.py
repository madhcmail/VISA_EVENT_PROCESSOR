from processor.structural_validation import validate_event
from processor.business_rules_validation import validate_business_rules

def process_event(event):
    # 1. structural validation
    is_structurally_valid, structural_error = validate_event(event)
    if not is_structurally_valid:
        return {"destination": "DLQ","reason": structural_error}

    # pass the event for business-rule validation
    status, reason = validate_business_rules(event)
    if status == "INVALID":
        return {"destination":"DYNAMODB", "validation_status": "INVALID","validation_reason": reason}

    # Business validation passed
    return {"destination": "DYNAMODB","validation_status": "VALID","validation_reason": "VALID_RECORD"}