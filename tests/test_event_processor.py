import pytest
from processor.event_processor import process_event

#structurally invalid event
structurally_invalid_event = {
        "event_id": "evt-001",
        "event_type": "transaction_authorizer_event",
        "event_timestamp": "2026-08-20T19:00:00Z",
        "producer_id": "auth-service-01",
        "target_client_id": "client-99",
        "event_payload": {
            "transaction_id": "tx-001",
            "account_id": "acc-001",
            "tran_amount": "ABC",
            "currency": "USD"
        }
    }

# 2. Structurally valid but business-invalid event
business_invalid_event = {
        "event_id": "evt-002",
        "event_type": "transaction_authorizer_event",
        "event_timestamp": "2026-08-20T19:00:00Z",
        "producer_id": "auth-service-01",
        "target_client_id": "client-99",
        "event_payload": {
            "transaction_id": "tx-002",
            "account_id": "acc-002",
            "tran_amount": -100,
            "currency": "USD"
        }
    }

# 3. Completely valid event
valid_event = {
        "event_id": "evt-003",
        "event_type": "transaction_authorizer_event",
        "event_timestamp": "2026-08-19T22:00:00Z",
        "producer_id": "auth-service-01",
        "target_client_id": "client-99",
        "event_payload": {
            "transaction_id": "tx-003",
            "account_id": "acc-003",
            "tran_amount": 100,
            "currency": "USD"
        }
    }


test_cases = [( "Structurally Invalid", structurally_invalid_event,"DLQ",None,None),
    ("Business Invalid",business_invalid_event,"DYNAMODB","INVALID","NON_POSITIVE_TRANSACTION_AMOUNT"),
    ("Completely Valid",valid_event,"DYNAMODB","VALID","VALID_RECORD")]

@pytest.mark.parametrize(
        "test_name,event,expected_destination,expected_status,expected_reason",
        test_cases
        )

def test_process_event(test_name,event,expected_destination,expected_status,expected_reason):
    result = process_event(event)

    assert result["destination"] == expected_destination

    if expected_destination == "DYNAMODB":
        assert result["validation_status"] == expected_status
        assert result["validation_reason"] == expected_reason

