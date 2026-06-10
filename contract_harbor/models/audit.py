from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List


@dataclass
class AuditEvent:
    event_type: str
    dataset: str
    actor: str
    message: str
    created_at: datetime = field(default_factory=datetime.utcnow)
    attributes: Dict[str, object] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, object]:
        return {
            "event_type": self.event_type,
            "dataset": self.dataset,
            "actor": self.actor,
            "message": self.message,
            "created_at": self.created_at.isoformat(),
            "attributes": dict(self.attributes),
        }


@dataclass
class AuditTrail:
    dataset: str
    events: List[AuditEvent] = field(default_factory=list)

    def append(self, event: AuditEvent) -> None:
        self.events.append(event)

    def latest(self, limit: int = 10) -> List[AuditEvent]:
        return self.events[-limit:]

    def to_dict(self) -> Dict[str, object]:
        return {"dataset": self.dataset, "events": [event.to_dict() for event in self.events]}

