"""Show which requirements your evidence supports, and where it is missing or old."""

import json
from datetime import date
from pathlib import Path

FRAMEWORKS = {
    "nist": "NIST SP 800-53", "fedramp": "FedRAMP (through NIST SP 800-53)", "iso27001": "ISO/IEC 27001:2022",
    "soc2": "SOC 2", "hipaa": "HIPAA Security Rule", "pci": "PCI DSS 4.0.1",
}
CONTROLS = json.loads(Path(__file__).with_name("controls.json").read_text(encoding="utf-8"))


def references(control, framework):
    """FedRAMP baselines are built from NIST SP 800-53, so they share its references."""
    return CONTROLS[control]["nist" if framework == "fedramp" else framework]


def check(register, today):
    """Return (findings, summary). A finding is (severity, control, text)."""
    scope, evidence = register["frameworks"], register["evidence"]
    unknown = [f for f in scope if f not in FRAMEWORKS] + [e["control"] for e in evidence if e["control"] not in CONTROLS]
    if unknown or not scope:
        raise ValueError(f"unknown or missing names: {', '.join(unknown) or 'frameworks'}")

    findings, current = [], set()
    for control in CONTROLS:
        needed = [f for f in scope if references(control, f)]
        if not needed:
            continue
        add = lambda severity, text: findings.append((severity, control, text))
        items = [e for e in evidence if e["control"] == control]
        names = ", ".join(needed)
        if not items:
            add("high", f"no evidence. Affects {names}")
            continue
        newest = max(items, key=lambda e: date.fromisoformat(e["date"]))
        age = (today - date.fromisoformat(newest["date"])).days
        if age < 0:
            raise ValueError(f"{control}: evidence is dated in the future")
        if age > CONTROLS[control]["every_days"]:
            add("medium", f"newest evidence is {age} days old, suggested limit is {CONTROLS[control]['every_days']}. Affects {names}")
        else:
            current.add(control)
        for field in ("owner", "location"):
            if not newest.get(field):
                add("medium", f"evidence has no {field}")
    summary = []
    for framework in scope:
        mapped = [c for c in CONTROLS if references(c, framework)]
        summary.append((FRAMEWORKS[framework], len(current & set(mapped)), len(mapped)))
    return sorted(findings, key=lambda f: (f[0] != "high", f[1])), summary
