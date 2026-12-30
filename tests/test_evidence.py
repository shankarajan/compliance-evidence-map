import json
import re
import subprocess
import sys
from datetime import date

import pytest

from evidence_map.check import CONTROLS, FRAMEWORKS, check, references

TODAY = date(2026, 12, 30)
SHAPES = {
    "nist": r"[A-Z]{2}-\d+(\(\d+\))?", "iso27001": r"A\.[5-8]\.\d+|Clause \d+(\.\d+)*",
    "soc2": r"(CC\d|A1)\.\d", "hipaa": r"164\.3\d\d(\([a-z]+\)|\(\d+\)|\([A-Z]\))+", "pci": r"\d+(\.\d+)+",
}


def full(day="2026-12-20", **changes):
    return [{"control": c, "date": day, "owner": "me", "location": "x", **changes} for c in CONTROLS]


def test_map_is_complete_and_well_formed():
    for name, control in CONTROLS.items():
        assert control["what"] and control["every_days"] > 0 and control["nist"]
        for framework, shape in SHAPES.items():
            for reference in control[framework]:
                assert re.fullmatch(shape, reference), f"{name}: {reference}"


def test_fedramp_uses_nist():
    assert references("mfa", "fedramp") == references("mfa", "nist")


def test_all_current():
    findings, summary = check({"frameworks": list(FRAMEWORKS), "evidence": full()}, TODAY)
    assert findings == [] and all(have == total for _, have, total in summary)


def test_missing_and_old():
    evidence = [e for e in full() if e["control"] != "mfa"]
    evidence[0]["date"] = "2026-01-01"
    findings, _ = check({"frameworks": ["soc2"], "evidence": evidence}, TODAY)
    assert [f[0] for f in findings] == ["high", "medium"]
    assert findings[0][1] == "mfa"


def test_newest_evidence_counts():
    evidence = full() + full("2025-01-01")
    assert check({"frameworks": ["pci"], "evidence": evidence}, TODAY)[0] == []


def test_controls_without_a_match_are_not_demanded():
    evidence = [e for e in full() if e["control"] != "change-control"]
    assert check({"frameworks": ["hipaa"], "evidence": evidence}, TODAY)[0] == []


def test_owner_and_location():
    found = check({"frameworks": ["soc2"], "evidence": full(owner="", location="")}, TODAY)[0]
    assert len(found) == 2 * len(CONTROLS)


@pytest.mark.parametrize("register", [
    {"frameworks": [], "evidence": []}, {"frameworks": ["gdpr"], "evidence": []},
    {"frameworks": ["soc2"], "evidence": [{"control": "nope", "date": "2026-01-01"}]},
    {"frameworks": ["soc2"], "evidence": [{"control": "mfa", "date": "2027-06-01"}]},
])
def test_bad_registers(register):
    with pytest.raises(ValueError):
        check(register, TODAY)


def test_command_line(tmp_path):
    def cli(*args):
        return subprocess.run([sys.executable, "-m", "evidence_map", *args], capture_output=True, text=True)
    done = cli("examples/hospital-portal.json", "--today", "2026-12-30")
    assert done.returncode == 1 and "supplier-review: no evidence" in done.stdout
    assert "8.4" in cli("--show", "mfa").stdout
    assert cli("--show", "nope").returncode == 2
    file = tmp_path / "e.json"
    file.write_text(json.dumps({"frameworks": ["iso27001"], "evidence": full()}))
    assert cli(str(file), "--today", "2026-12-30").returncode == 0
