import hashlib
from typing import List

from contract_harbor.models import DataBatch, Record


def stable_record_key(record: Record) -> str:
    parts = []
    for key in sorted(record.keys()):
        parts.append("%s=%s" % (key, record.get(key)))
    return hashlib.sha1("|".join(parts).encode("utf-8")).hexdigest()


def deterministic_sample(batch: DataBatch, size: int = 20) -> List[Record]:
    if size <= 0:
        return []
    ranked = sorted(batch.records, key=stable_record_key)
    return ranked[:size]


def failing_record_sample(batch: DataBatch, rows: List[int], size: int = 20) -> List[Record]:
    sample: List[Record] = []
    for row in rows:
        index = row - 1
        if 0 <= index < len(batch.records):
            sample.append(batch.records[index])
        if len(sample) >= size:
            break
    return sample


def summarize_sample(records: List[Record]) -> List[dict]:
    summarized = []
    for record in records:
        summarized.append({key: _truncate(value) for key, value in record.items()})
    return summarized


def _truncate(value):
    text = str(value)
    if len(text) <= 80:
        return value
    return text[:77] + "..."

