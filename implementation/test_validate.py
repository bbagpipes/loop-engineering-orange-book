import copy
import importlib.util
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).parent
SPEC_PATH = ROOT / "examples" / "research-brief.loop.json"
MODULE_SPEC = importlib.util.spec_from_file_location("loop_validate", ROOT / "validate.py")
assert MODULE_SPEC and MODULE_SPEC.loader
VALIDATE = importlib.util.module_from_spec(MODULE_SPEC)
MODULE_SPEC.loader.exec_module(VALIDATE)


class ValidateLoopSpecTest(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))

    def test_example_is_valid(self):
        self.assertEqual(VALIDATE.validate_spec(self.spec), [])

    def test_rejects_unbounded_iteration_budget(self):
        invalid = copy.deepcopy(self.spec)
        invalid["budgets"]["max_iterations"] = 0
        self.assertIn(
            "budgets.max_iterations must be a positive number.",
            VALIDATE.validate_spec(invalid),
        )

    def test_rejects_self_verification(self):
        invalid = copy.deepcopy(self.spec)
        invalid["roles"]["verifier"] = invalid["roles"]["producer"]
        self.assertIn(
            "producer and verifier must have independent role definitions.",
            VALIDATE.validate_spec(invalid),
        )

    def test_rejects_missing_sensitive_action_gate(self):
        invalid = copy.deepcopy(self.spec)
        invalid["approval_gates"][0]["before"] = "save_draft"
        self.assertIn(
            "At least one sensitive external action must require approval.",
            VALIDATE.validate_spec(invalid),
        )

    def test_rejects_state_without_secret_redaction(self):
        invalid = copy.deepcopy(self.spec)
        invalid["state"]["redact_secrets"] = False
        self.assertIn(
            "state.redact_secrets must be true.", VALIDATE.validate_spec(invalid)
        )


if __name__ == "__main__":
    unittest.main()
