class AlgoTradeError(Exception):
    """Base exception for all AlgoTrade platform errors."""

    pass


class ConfigError(AlgoTradeError):
    """Raised when there is an issue with loading or validating configuration."""

    pass


class InvalidTransitionError(AlgoTradeError):
    """Raised when an order attempts an illegal state transition."""

    pass


class RiskLimitViolationError(AlgoTradeError):
    """Raised when an order intent violates risk rules and is rejected."""

    pass


class SystemHaltedError(AlgoTradeError):
    """Raised when an operation is attempted while the system is halted or killed."""

    pass


class StaleDataError(AlgoTradeError):
    """Raised when market data is stale and orders cannot be processed."""

    pass


class ExchangeAPIError(AlgoTradeError):
    """Raised when an API call to the exchange fails or returns an error."""

    pass


class ReconciliationError(AlgoTradeError):
    """Raised when there is a mismatch during state reconciliation between local and exchange."""

    pass


class DuplicateOrderError(AlgoTradeError):
    """Raised when a duplicate order request (matching client_order_id) is detected."""

    pass
