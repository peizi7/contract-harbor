import unittest

from contract_harbor.models.audit import AuditEvent, AuditTrail
from contract_harbor.storage.audit_log import AuditLog
from tests.helpers import temp_dir


class AuditStorageTests(unittest.TestCase):
    def test_audit_event_serializes_attributes(self):
        event = AuditEvent("validation", "orders", "tester", "validated file", attributes={"score": 100})
        payload = event.to_dict()
        self.assertEqual(payload["event_type"], "validation")
        self.assertEqual(payload["attributes"]["score"], 100)

    def test_audit_trail_keeps_latest_events(self):
        trail = AuditTrail("orders")
        for index in range(5):
            trail.append(AuditEvent("event", "orders", "tester", str(index)))
        self.assertEqual(len(trail.latest(2)), 2)
        self.assertEqual(trail.latest(1)[0].message, "4")

    def test_audit_log_round_trip(self):
        with temp_dir() as directory:
            log = AuditLog(directory)
            log.append(AuditEvent("validation", "orders", "tester", "ok"))
            rows = log.read("orders")
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["message"], "ok")

    def test_audit_log_filter_by_type(self):
        with temp_dir() as directory:
            log = AuditLog(directory)
            log.append(AuditEvent("validation", "orders", "tester", "ok"))
            log.append(AuditEvent("quarantine", "orders", "tester", "bad"))
            rows = log.filter_by_type("orders", "quarantine")
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["message"], "bad")


if __name__ == "__main__":
    unittest.main()

