from algotrade.logging.redaction import REDACTED_PLACEHOLDER, SecretRedactor


def test_secret_redactor_key_redaction():
    redactor = SecretRedactor()

    event_dict = {
        "event": "login",
        "api_key": "my_api_key",
        "nested": {
            "api_secret": "my_secret",
            "normal_field": "hello",
        },
        "list_field": [
            {"token": "my_token"},
            {"other": "clean"},
        ],
    }

    redacted = redactor(None, "info", event_dict)

    assert redacted["api_key"] == REDACTED_PLACEHOLDER
    assert redacted["nested"]["api_secret"] == REDACTED_PLACEHOLDER
    assert redacted["nested"]["normal_field"] == "hello"
    assert redacted["list_field"][0]["token"] == REDACTED_PLACEHOLDER
    assert redacted["list_field"][1]["other"] == "clean"


def test_secret_redactor_value_redaction():
    api_key = "some_secret_key_123"
    api_secret = "another_secret_value_xyz"  # noqa: S105
    redactor = SecretRedactor(sensitive_values=[api_key, api_secret])

    # Text string replacement test
    event_dict = {
        "event": f"failed to connect with key {api_key} and secret {api_secret}",
        "normal_field": "clean_value",
    }

    redacted = redactor(None, "error", event_dict)

    expected_event = f"failed to connect with key {REDACTED_PLACEHOLDER} and secret {REDACTED_PLACEHOLDER}"
    assert redacted["event"] == expected_event
    assert redacted["normal_field"] == "clean_value"
