from processor.structural_validation import validate_event


# 1. A  valid event example
valid_transaction = {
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

# 2. structurally invalid - missing currency
invalid_missing_currency = {
        "event_id": "8fa3c072-4d22-4a0b-991d-7ea88f98d123",
        "event_type": "transaction_authorizer_event",
        "event_timestamp": "2026-08-20T17:00:00Z",
        "producer_id": "auth-service-01",
        "target_client_id": "client-99",
        "event_payload": {
            "transaction_id": "tx-55421",
            "account_id": "acc-9876",
            "tran_amount": "150",            
        }
    }   

#3. structurally invalid - tran_amount data type is incorrect
invalid_wrong_data_type = {
         "event_id": "8fa3c072-4d22-4a0b-991d-7ea88f98d123",
         "event_type": "transaction_authorizer_event",
         "event_timestamp": "2026-08-20T17:00:00Z",
         "producer_id": "auth-service-01",
         "target_client_id": "client-99",
         "event_payload": {
             "transaction_id": "tx-55421",
             "account_id": "acc-9876",
             "tran_amount": "ABC",  
             "currency" : "USD"
        }
    }
    
 

def test_valid_transaction_event():
    is_valid, error = validate_event(valid_transaction)

    assert is_valid is True
    assert error is None

def test_missing_required_field():
    is_valid, error = validate_event(invalid_missing_currency)

    assert is_valid is False
    assert "currency" in error

def test_invalid_wrong_data_type():
    is_valid, error = validate_event(invalid_wrong_data_type)

    assert is_valid is False
    assert "tran_amount" in error


