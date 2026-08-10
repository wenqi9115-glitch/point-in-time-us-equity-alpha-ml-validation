import unittest
from pathlib import Path

from src.audit_release import audit


ROOT = Path(__file__).resolve().parents[1]


class ReleaseContractTests(unittest.TestCase):
    def test_public_release_contains_no_forbidden_material(self):
        self.assertEqual(audit(ROOT), [])

    def test_required_repository_files_exist(self):
        required = [
            "README.md",
            "LICENSE",
            "configs/research_contract.json",
            "data/aggregate/model_summary.csv",
            "docs/data_contract.md",
            "docs/methodology.md",
            "docs/limitations.md",
            "notebooks/01_walk_forward_ml_audit.ipynb",
            "reports/final_model_risk_audit.md",
        ]
        missing = [path for path in required if not (ROOT / path).is_file()]
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
