from abc import ABC, abstractmethod

from contract_harbor.models import Contract, DataBatch, RuleResult, RuleSpec


class ValidationRule(ABC):
    name = "base"

    def __init__(self, spec: RuleSpec):
        self.spec = spec

    @abstractmethod
    def evaluate(self, contract: Contract, batch: DataBatch) -> RuleResult:
        raise NotImplementedError

    def result(self, passed: bool, findings=None, metrics=None) -> RuleResult:
        return RuleResult(
            rule_name=self.name,
            passed=passed,
            findings=list(findings or []),
            metrics=dict(metrics or {}),
        )

