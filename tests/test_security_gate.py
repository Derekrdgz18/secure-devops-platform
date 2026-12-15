import json
import subprocess
import sys
from pathlib import Path

import pytest

GATE = Path(__file__).resolve().parents[1] / "scripts" / "security_gate.py"


@pytest.mark.parametrize(
    "severity,fixed_version,expected_exit",
    [
        ("CRITICAL", "", 1),
        ("HIGH", "1.1.0", 1),
        ("HIGH", "", 0),
    ],
)
def test_security_gate(tmp_path, severity, fixed_version, expected_exit):
    report = {
        "Results": [
            {
                "Vulnerabilities": [
                    {
                        "VulnerabilityID": "TEST-VULNERABILITY",
                        "PkgName": "test-package",
                        "InstalledVersion": "1.0.0",
                        "Severity": severity,
                        "FixedVersion": fixed_version,
                    }
                ]
            }
        ]
    }

    report_path = tmp_path / "report.json"
    report_path.write_text(json.dumps(report))

    result = subprocess.run(
        [sys.executable, str(GATE), str(report_path), "test-image"],
        capture_output=True,
        text=True,
    )

    assert result.returncode == expected_exit