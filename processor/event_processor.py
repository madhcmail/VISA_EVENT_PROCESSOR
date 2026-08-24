from datetime import datetime, timezone
from processor.structural_validation import validate_event
from processor.business_rules_validation import validate_business_rules
from processor.persistence import persist_event


def process_event(event):
    # 1. structural validation
    is_structurally_valid, structural_error = validate_event(event)
    if not is_structurally_valid:
        return {"destination": "DLQ","reason": structural_error}

    # pass the event for business-rule validation
    status, reason = validate_business_rules(event)
    event['validation_status'] = status

    if status == "INVALID":
        event['validation_reason'] = reason
    else:
        event['validation_reason'] = 'VALID_RECORD'

    event['processed_timestamp'] = datetime.now(timezone.utc).isoformat()
    
    # persist the enriched event
    persist_event(event)

    return {"destination":"DYNAMODB", "validation_status": event['validation_status'],"validation_reason": event['validation_reason']}