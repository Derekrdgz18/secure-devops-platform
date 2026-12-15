import json
import subprocess
import sys

report_path = sys.argv[1]
image = sys.argv[2]

with open(report_path) as f:
    report = json.load(f)

results = report.get("Results")

if not isinstance(results, list) or not results:
    sys.exit("ERROR: Invalid or empty scan report")


def verify_setuptools_exception():
    check = """
import importlib.util
import json
import pip
from pathlib import Path

vendor = Path(pip.__file__).parent / "_vendor"
sbom = json.loads((vendor / "bom.cdx.json").read_text())

matches = any(
    c.get("name") == "setuptools" and c.get("version") == "70.3.0"
    for c in sbom.get("components", [])
)

valid = (
    pip.__version__ == "26.3"
    and matches
    and importlib.util.find_spec("setuptools") is None
    and not (vendor / "setuptools").exists()
    and not any(Path("/usr/local/lib").rglob("package_index.py"))
    and not any(Path("/usr/lib").rglob("package_index.py"))
)

raise SystemExit(0 if valid else 1)
"""
    result = subprocess.run([
        "docker", "run", "--rm",
        "--entrypoint", "python", image,
        "-c", check
    ])
    return result.returncode == 0


blocked = []
monitored = 0
exceptions = 0

for result in results:
    for v in (result.get("Vulnerabilities") or []):
        severity = v["Severity"]
        cve = v["VulnerabilityID"]
        package = v["PkgName"]
        fixed = v.get("FixedVersion")

        if (
            severity == "HIGH"
            and cve == "CVE-2025-47273"
            and package == "setuptools"
            and v["InstalledVersion"] == "70.3.0"
            and verify_setuptools_exception()
        ):
            exceptions += 1
            print(f"REVIEWED FALSE POSITIVE: {cve}")
            continue

        if severity == "CRITICAL" or (
            severity == "HIGH" and fixed
        ):
            blocked.append(f"{severity}: {package} - {cve}")
        else:
            monitored += 1

print(f"Monitored findings: {monitored}")
print(f"Validated exceptions: {exceptions}")
print(f"Blocking findings: {len(blocked)}")

for finding in blocked:
    print(f"BLOCKED: {finding}")

if blocked:
    sys.exit("SECURITY GATE FAILED")

print("SECURITY GATE PASSED")