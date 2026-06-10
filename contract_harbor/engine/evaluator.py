from datetime import datetime
from typing import List

from contract_harbor.engine.context import ValidationContext
from contract_harbor.engine.policy import AcceptancePolicy
from contract_harbor.engine.profiler import profile_batch
from contract_harbor.engine.remediation import build_remediation_plan
from contract_harbor.engine.registry import build_rule
from contract_harbor.engine.scoring import passed_results, score_results
from contract_harbor.models import RuleResult, ValidationReport


class ContractEvaluator:
    def __init__(self):
        self.policy = AcceptancePolicy()

    def evaluate(self, context: ValidationContext) -> ValidationReport:
        results: List[RuleResult] = []
        for spec in context.contract.enabled_rules():
            rule = build_rule(spec)
            results.append(rule.evaluate(context.contract, context.batch))
        score = score_results(results)
        passed = passed_results(results)
        report = ValidationReport(
            contract_name=context.contract.name,
            contract_version=context.contract.version,
            dataset=context.contract.dataset,
            data_path=str(context.batch.path),
            generated_at=datetime.utcnow(),
            passed=passed,
            score=score,
            row_count=context.batch.row_count,
            file_format=context.batch.format_name,
            results=results,
            summary={},
        )
        report.summary = self._build_summary(context, results, report)
        return report

    def _build_summary(self, context: ValidationContext, results: List[RuleResult], report: ValidationReport):
        findings = sum(len(result.findings) for result in results)
        failed_rules = [result.rule_name for result in results if not result.passed]
        profile = profile_batch(context.batch)
        decision = self.policy.decide(report)
        return {
            "findings": findings,
            "failed_rules": failed_rules,
            "warnings": list(context.batch.warnings),
            "columns_seen": list(context.batch.columns),
            "byte_size": context.batch.byte_size,
            "profile": profile.to_dict(),
            "decision": decision.to_dict(),
            "remediation": build_remediation_plan(report),
        }
