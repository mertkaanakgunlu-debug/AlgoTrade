from typing import Any

REDACT_KEYS = {
    "api_key",
    "api_secret",
    "secret",
    "token",
    "password",
    "key",
    "signature",
}
REDACTED_PLACEHOLDER = "[REDACTED]"


class SecretRedactor:
    """Structlog processor to redact sensitive keys and values from logs."""

    def __init__(
        self,
        redact_keys: set[str] | None = None,
        sensitive_values: list[str] | None = None,
    ):
        self.redact_keys = redact_keys or REDACT_KEYS
        # Only track non-empty, non-trivial values for value redaction
        self.sensitive_values = [v for v in (sensitive_values or []) if v and len(v) > 4]

    def __call__(
        self,
        logger: Any,
        method_name: str,
        event_dict: dict[str, Any],
    ) -> dict[str, Any]:
        return self._redact(event_dict)

    def _redact(self, data: Any) -> Any:
        if isinstance(data, dict):
            return {
                k: REDACTED_PLACEHOLDER if k.lower() in self.redact_keys else self._redact(v) for k, v in data.items()
            }
        elif isinstance(data, list):
            return [self._redact(item) for item in data]
        elif isinstance(data, str):
            for val in self.sensitive_values:
                if val in data:
                    data = data.replace(val, REDACTED_PLACEHOLDER)
            return data
        return data
