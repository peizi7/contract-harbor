from dataclasses import dataclass
from typing import Dict, List


@dataclass
class DevelopmentTask:
    category: str
    title: str
    likely_files: List[str]
    verification: str

    def to_dict(self) -> Dict[str, object]:
        return {
            "category": self.category,
            "title": self.title,
            "likely_files": list(self.likely_files),
            "verification": self.verification,
        }


def built_in_task_catalog() -> List[DevelopmentTask]:
    return [
        DevelopmentTask(
            "bug_fix",
            "CSV rows with trailing delimiters should preserve empty final columns",
            ["contract_harbor/io/csv_reader.py", "tests/test_readers.py"],
            "python -m unittest tests.test_readers",
        ),
        DevelopmentTask(
            "feature",
            "Add regex validation to contract rules",
            ["contract_harbor/rules/regex_check.py", "contract_harbor/engine/registry.py"],
            "python -m unittest discover -s tests",
        ),
        DevelopmentTask(
            "api_change",
            "Expose remediation suggestions in HTTP validation responses",
            ["contract_harbor/server/handlers.py", "contract_harbor/engine/remediation.py"],
            "python -m unittest tests.test_server",
        ),
        DevelopmentTask(
            "test_expansion",
            "Add coverage for JSONL parser failures and row limits",
            ["contract_harbor/io/jsonl_reader.py", "tests/test_readers.py"],
            "python -m unittest tests.test_readers",
        ),
        DevelopmentTask(
            "refactor",
            "Split scoring policy from validation execution",
            ["contract_harbor/engine/scoring.py", "contract_harbor/engine/policy.py"],
            "python -m unittest tests.test_service",
        ),
    ]

