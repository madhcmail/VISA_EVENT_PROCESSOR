def validate_business_rules(event):
    event_type = event.get("event_type")
    event_payload = event.get("event_payload")
    if event_type == "transaction_authorizer_event":
        transaction_amt  = event_payload.get("tran_amount")

        if transaction_amt > 0 :
            return "VALID", None
        else:
            return "INVALID" , "NON_POSITIVE_TRANSACTION_AMOUNT"
    elif event_type == "system_monitoring_event":
        metric_id = event_payload.get("metric_id")

        if metric_id > 0:
            return "VALID", None
        else:
            return "INVALID", "NON_POSITIVE_METRIC_ID"

    elif event_type == "user_login_event":
        status = event_payload.get("status")

        if status in {"SUCCESS", "FAILURE"}:
            return "VALID", None
        else:
            return "INVALID", "INVALID_LOGIN_STATUS"

    elif event_type == "user_profile_event":
        user_action = event_payload.get("user_action")

        if user_action in {"signup", "profile_update", "delete"}:
            return "VALID", None
        else:
            return "INVALID", "INVALID_USER_ACTION"

    else:
        return "INVALID", "UNKNOWN_EVENT_TYPE"