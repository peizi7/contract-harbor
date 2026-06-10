class ContractHarborError(Exception):
    """Base exception for domain errors."""


class ContractLoadError(ContractHarborError):
    """Raised when a contract cannot be read or normalized."""


class DataReadError(ContractHarborError):
    """Raised when a data file cannot be parsed."""


class RuleConfigurationError(ContractHarborError):
    """Raised when a rule has invalid configuration."""


class ValidationExecutionError(ContractHarborError):
    """Raised when validation cannot be completed."""

