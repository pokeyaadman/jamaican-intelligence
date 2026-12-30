"""Synthetic intake guard; not a production security boundary."""
import unittest
def accept(record):
    if not isinstance(record, dict) or set(record) != {"synthetic", "dataset", "fixture_id"}:
        return False
    return (record["synthetic"] is True and record["dataset"] in ("JAM-LANG","JAM-CULT","JAM-BIZ")
            and isinstance(record["fixture_id"], str) and record["fixture_id"] in ("TEST-001","TEST-002","TEST-003"))
def public_export(record):
    raise PermissionError("v1.6 public export disabled")
class GuardTests(unittest.TestCase):
    def test_fixture(self):
        self.assertTrue(accept(dict(synthetic=True,dataset="JAM-LANG",fixture_id="TEST-001")))
    def test_real(self):
        self.assertFalse(accept(dict(synthetic=False,dataset="JAM-LANG",fixture_id="TEST-001")))
    def test_extra(self):
        self.assertFalse(accept(dict(synthetic=True,dataset="JAM-BIZ",fixture_id="TEST-001",contact="synthetic")))
    def test_unknown(self):
        self.assertFalse(accept(dict(synthetic=True,dataset="OTHER",fixture_id="TEST-001")))
    def test_export(self):
        with self.assertRaises(PermissionError): public_export({})
if __name__ == "__main__": unittest.main()
