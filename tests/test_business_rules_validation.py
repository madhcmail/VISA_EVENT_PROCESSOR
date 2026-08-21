from processor.business_rules_validation import validate_business_rules
import pytest

# 1. Valid transaction
valid_transaction = {
        "event_id": "evt-001",
        "event_type": "transaction_authorizer_event",
        "event_timestamp": "2026-08-19T22:00:00Z",
        "producer_id": "auth-service-01",
        "target_client_id": "client-99",
        "event_payload": {
            "transaction_id": "tx-55421",
            "account_id": "acc-9876",
            "tran_amount": 150,
            "currency": "USD"
        }
    }

 # 2. Invalid transaction
invalid_transaction = {
        "event_id": "evt-002",
        "event_type": "transaction_authorizer_event",
        "event_timestamp": "2026-08-19T22:00:00Z",
        "producer_id": "auth-service",
        "target_client_id": "client-99",
        "event_payload": {
            "transaction_id": "tx-55422",
            "account_id": "acc-9877",
            "tran_amount": -150,
            "currency": "USD"
        }
    }

 # 3. Valid system monitoring event
valid_monitoring = {
        "event_id": "evt-003",
        "event_type": "system_monitoring_event",
        "event_timestamp": "2026-08-19T22:00:00Z",
        "producer_id": "monitoring-service",
        "target_client_id": "client-99",
        "event_payload": {
            "metric_name": "cpu_usage",
            "metric_id": 101,
            "resource_id": "server-01"
        }
    }

# 4. Invalid system monitoring event
invalid_monitoring = {
        "event_id": "evt-004",
        "event_type": "system_monitoring_event",
        "event_timestamp": "2026-08-19T22:00:00Z",
        "producer_id": "monitoring-service",
        "target_client_id": "client-99",
        "event_payload": {
            "metric_name": "cpu_usage",
            "metric_id": -1,
            "resource_id": "server-01"
        }
    }

 # 5. Valid login event
valid_login = {
        "event_id": "evt-005",
        "event_type": "user_login_event",
        "event_timestamp": "2026-08-19T22:00:00Z",
        "producer_id": "login-service",
        "target_client_id": "client-99",
        "event_payload": {
            "user_id": 12345,
            "login_timestamp": "2026-08-19T21:59:00Z",
            "status": "SUCCESS",
            "device_type": "mobile"
        }
    }

 # 6. Invalid login event
invalid_login = {
        "event_id": "evt-006",
        "event_type": "user_login_event",
        "event_timestamp": "2026-08-19T22:00:00Z",
        "producer_id": "login-service",
        "target_client_id": "client-99",
        "event_payload": {
            "user_id": 12345,
            "login_timestamp": "2026-08-19T21:59:00Z",
            "status": "UNKNOWN",
            "device_type": "mobile"
        }
    }

 # 7. Valid profile event
valid_profile = {
        "event_id": "evt-007",
        "event_type": "user_profile_event",
        "event_timestamp": "2026-08-19T22:00:00Z",
        "producer_id": "profile-service",
        "target_client_id": "client-99",
        "event_payload": {
            "user_id": 12345,
            "user_action": "profile_update"
        }
    }

# 8. Invalid profile event
invalid_profile = {
        "event_id": "evt-008",
        "event_type": "user_profile_event",
        "event_timestamp": "2026-08-19T22:00:00Z",
        "producer_id": "profile-service",
        "target_client_id": "client-99",
        "event_payload": {
            "user_id": 12345,
            "user_action": "password_reset"
        }
    }


test_cases = [
    ("Valid Transaction", valid_transaction, "VALID", None),
    ("Invalid Transaction",invalid_transaction, "INVALID","NON_POSITIVE_TRANSACTION_AMOUNT"),
    ("Valid Monitoring", valid_monitoring, "VALID", None),
    ("Invalid Monitoring",invalid_monitoring,"INVALID","NON_POSITIVE_METRIC_ID"),
    ("Valid Login", valid_login, "VALID", None),
    ("Invalid Login",invalid_login,"INVALID","INVALID_LOGIN_STATUS"),
    ("Valid Profile", valid_profile, "VALID", None),
    ("Invalid Profile",invalid_profile,"INVALID","INVALID_USER_ACTION")
]

@pytest.mark.parametrize(
    "test_name,event,expected_status,expected_reason",
    test_cases
)
def test_business_rules(test_name,event,expected_status,expected_reason):
    status, reason = validate_business_rules(event)

    assert status == expected_status
    assert reason == expected_reason
