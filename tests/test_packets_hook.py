from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from domain_chip_self_observer.runtime import process_handoff_payload  # noqa: E402


FIXTURE_PATH = ROOT / "tests" / "fixtures" / "observer_handoff.json"


class PacketsHookTests(unittest.TestCase):
    def test_process_handoff_payload_returns_expected_contract(self) -> None:
        payload = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))

        result = process_handoff_payload(payload)

        self.assertEqual(result["returncode"], 0)
        self.assertEqual(result["result"]["packet_count"], 6)
        self.assertEqual(
            result["result"]["packet_kinds"],
            [
                "incident_report",
                "reflection_digest",
                "repair_plan",
                "security_advisory",
                "self_observation",
            ],
        )
        self.assertGreaterEqual(len(result["result"]["diagnoses"]), 2)
        self.assertGreaterEqual(len(result["result"]["repair_candidates"]), 1)
        self.assertGreaterEqual(len(result["result"]["security_findings"]), 1)
        for diagnosis in result["result"]["diagnoses"]:
            self.assertTrue(diagnosis["based_on_packet_ids"])
        for repair in result["result"]["repair_candidates"]:
            self.assertEqual(repair["autonomy_class"], "proposal_only")
            self.assertTrue(repair["based_on_packet_ids"])
        for finding in result["result"]["security_findings"]:
            self.assertTrue(finding["based_on_packet_ids"])

    def test_empty_bundle_is_safe(self) -> None:
        payload = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        payload["packet_bundle"]["packets"] = []
        payload["packet_bundle"]["counts_by_kind"] = {}
        payload["packet_bundle"]["packet_count"] = 0

        result = process_handoff_payload(payload)

        self.assertEqual(result["returncode"], 0)
        self.assertEqual(result["result"]["packet_count"], 0)
        self.assertEqual(result["result"]["diagnoses"], [])
        self.assertEqual(result["result"]["repair_candidates"], [])
        self.assertEqual(result["result"]["security_findings"], [])

    def test_bad_schema_version_fails_clearly(self) -> None:
        payload = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        payload["schema_version"] = "spark-observer-handoff.v0"

        result = process_handoff_payload(payload)

        self.assertEqual(result["returncode"], 2)
        self.assertIn("Unsupported schema_version", result["stderr"])

    def test_malformed_bundle_fails_clearly(self) -> None:
        payload = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        payload["packet_bundle"]["packets"] = {"bad": "shape"}

        result = process_handoff_payload(payload)

        self.assertEqual(result["returncode"], 2)
        self.assertIn("packet_bundle.packets must be a list", result["stderr"])

    def test_secret_like_strings_are_redacted_from_output(self) -> None:
        payload = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        payload["packet_bundle"]["packets"][0]["summary"] = "dispatch used sk-abcdefghijklmnopqrstuvwxyz123456"

        result = process_handoff_payload(payload)
        serialized = json.dumps(result)

        self.assertEqual(result["returncode"], 0)
        self.assertNotIn("sk-abcdefghijklmnopqrstuvwxyz123456", serialized)
        self.assertNotIn("gho_", serialized)

    def test_cli_packets_command_writes_output_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "output.json"
            command = [
                sys.executable,
                "-m",
                "src.domain_chip_self_observer",
                "packets",
                "--input",
                str(FIXTURE_PATH),
                "--output",
                str(output_path),
            ]
            completed = subprocess.run(
                command,
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertTrue(output_path.exists())
            payload = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(payload["returncode"], 0)
            self.assertIn("Reviewed 6 packets", payload["stdout"])


if __name__ == "__main__":
    unittest.main()
