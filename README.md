# compliance-evidence-map

[![tests](https://github.com/shankarajan/compliance-evidence-map/actions/workflows/tests.yml/badge.svg)](https://github.com/shankarajan/compliance-evidence-map/actions/workflows/tests.yml)

One access review can support NIST, ISO 27001, SOC 2, HIPAA, PCI DSS and FedRAMP at the same time. Many teams still collect it six times. This map covers 18 technical controls, shows which requirements each one supports, and warns you when evidence is missing or old.

**Jump to:** [Start](#start) · [Use cases](#use-cases) · [Architecture](#architecture) · [The map](#the-map) · [Good evidence](#what-good-evidence-looks-like) · [Dates to know](#dates-to-know) · [Register](#register-reference) · [Limits](#assumptions-and-limits) · [Sources](#official-sources)

## Start

Requires Python 3.11 or later and has no dependencies.

```bash
git clone https://github.com/shankarajan/compliance-evidence-map.git
cd compliance-evidence-map
python -m evidence_map examples/hospital-portal.json --today 2026-12-30
```

```text
Current evidence, for the controls in this map only:
  HIPAA Security Rule: 13 of 15
  SOC 2: 16 of 18
Findings: 3
  high   supplier-review: no evidence. Affects hipaa, soc2
  medium backup-restore: newest evidence is 323 days old, suggested limit is 180. Affects hipaa, soc2
  medium offboarding: evidence has no owner
```

**These numbers are not a compliance score.** Each framework has many more requirements than this map covers.

## Use cases

**1. A hospital portal under HIPAA that also needs SOC 2.** This is the example above. The missing supplier review and the old restore test hurt both, so they come first.

**2. A payment service adding ISO 27001 to PCI DSS.** Set `"frameworks": ["pci", "iso27001"]`. Most technical evidence is reused. What remains is mostly the ISO management system: scope, risk treatment, internal audit and management review.

**3. A cloud product aiming for FedRAMP.** Start from your NIST SP 800-53 evidence, then read [the dates below](#dates-to-know), because the program is changing.

**4. One question from a customer or auditor.** Ask what a control relates to:

```bash
python -m evidence_map --show mfa
```

```text
mfa: Sign-in needs more than a password
  NIST SP 800-53: IA-2(1), IA-2(2)
  FedRAMP (through NIST SP 800-53): IA-2(1), IA-2(2)
  ISO/IEC 27001:2022: A.8.5
  SOC 2: CC6.1
  HIPAA Security Rule: 164.312(d)
  PCI DSS 4.0.1: 8.4
```

**5. No surprises before the audit.** Run it every week in a pipeline. It exits with 1 when something goes stale.

## Architecture

![Workflow from tools that produce evidence, through a register and a map, to the frameworks](docs/architecture.svg)

Open and edit in draw.io: [architecture](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fshankarajan%2Fcompliance-evidence-map%2Fmain%2Fdocs%2Farchitecture.drawio) · [workflow](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fshankarajan%2Fcompliance-evidence-map%2Fmain%2Fdocs%2Fworkflow.drawio)

![One piece of evidence, reused, as a flowchart](docs/workflow.svg)

## The map

| Control | NIST SP 800-53 | ISO/IEC 27001:2022 | SOC 2 | HIPAA | PCI DSS 4.0.1 |
|---|---|---|---|---|---|
| access-review | AC-2, AC-6 | A.5.18 | CC6.2, CC6.3 | 164.308(a)(4) | 7.2.4 |
| admin-access | AC-6 | A.8.2 | CC6.3 | 164.312(a)(1) | 7.2 |
| backup-restore | CP-4, CP-9 | A.8.13 | A1.2, A1.3 | 164.308(a)(7) | |
| change-control | CM-3 | A.8.32 | CC8.1 | | 6.5.1 |
| encryption-at-rest | SC-28, SC-12 | A.8.24 | CC6.1 | 164.312(a)(2)(iv) | 3.5, 3.6 |
| encryption-in-transit | SC-8 | A.8.24 | CC6.7 | 164.312(e)(1) | 4.2 |
| incident-response | IR-3, IR-4, IR-8 | A.5.24, A.5.26 | CC7.4 | 164.308(a)(6) | 12.10 |
| log-review | AU-6, SI-4 | A.8.16 | CC7.2 | 164.308(a)(1)(ii)(D) | 10.4 |
| logging | AU-2, AU-9, AU-12 | A.8.15 | CC7.2 | 164.312(b) | 10.2, 10.3 |
| mfa | IA-2(1), IA-2(2) | A.8.5 | CC6.1 | 164.312(d) | 8.4 |
| network-boundary | SC-7 | A.8.20, A.8.22 | CC6.6 | | 1.2, 1.3, 1.4 |
| offboarding | PS-4, AC-2 | A.5.18, A.6.5 | CC6.2 | 164.308(a)(3)(ii)(C) | 8.2.5 |
| patching | SI-2 | A.8.8 | CC7.1 | 164.308(a)(1)(ii)(B) | 6.3.3 |
| risk-assessment | RA-3 | Clauses 6.1.2, 8.2 | CC3.2 | 164.308(a)(1)(ii)(A) | 12.3 |
| secure-configuration | CM-2, CM-6 | A.8.9 | CC7.1 | | 2.2 |
| supplier-review | SA-9, SR-6 | A.5.19, A.5.22 | CC9.2 | 164.308(b)(1) | 12.8 |
| training | AT-2, AT-4 | A.6.3 | CC1.4 | 164.308(a)(5) | 12.6 |
| vulnerability-scan | RA-5 | A.8.8 | CC7.1 | 164.308(a)(1)(ii)(A) | 11.3 |

An empty cell means no direct match in this map. It does not mean the framework ignores the topic.

"Supports" is weaker than "satisfies". PCI DSS often sets an exact frequency or method, where ISO 27001 lets you choose from your risks. Read the original text for each one you rely on.

## What good evidence looks like

| Weak | Strong |
|---|---|
| A policy that says access is reviewed | The review itself: list, decisions, date and name |
| A screenshot with no date | An export with date, system and scope |
| "Backups are configured" | A restore, with start time, end time and a check of the data |
| A scan report | The scan, plus tickets showing what was fixed |
| One perfect example | A sample from the whole period |

Never keep patient data, card numbers or passwords in evidence. Hide them before you save it.

## Dates to know

Checked in December 2026. Confirm them before you plan.

| Program | What is changing |
|---|---|
| FedRAMP | The Consolidated Rules for 2026 become mandatory on January 1, 2027. New Rev5 applications stop on June 11, 2027, in favor of FedRAMP 20x, which uses Key Security Indicators |
| HIPAA | A large update to the Security Rule was proposed in January 2025. Final action is now planned for July 2027 at the earliest. The current rule still applies |
| NIST SP 800-53 | Release 5.2.0 was issued in August 2025 |

**FedRAMP 20x is not covered.** This map follows the NIST controls behind Rev5.

## Register reference

Copy [`examples/hospital-portal.json`](examples/hospital-portal.json).

| Field | Meaning |
|---|---|
| `frameworks` | Any of `nist`, `fedramp`, `iso27001`, `soc2`, `hipaa` and `pci` |
| `control` | A name from the map |
| `date` | When the activity happened, not when you filed it |
| `owner` | Who can explain it to an auditor |
| `location` | A ticket or link. Do not put the evidence here |

| Exit code | Meaning |
|---|---|
| 0 | No findings |
| 1 | At least one finding |
| 2 | The register could not be used |

## Assumptions and limits

- **Not legal or audit advice.** The map is one practitioner's reading, not approved by any standards body, auditor or regulator. Your auditor decides.
- The suggested ages, such as 90 days, are starting points in `controls.json`. Your framework, contract or auditor may set others.
- It covers technical controls. Physical security, privacy and governance are mostly outside it.
- It uses reference numbers and its own short descriptions. It does not contain the text of any standard. ISO, PCI DSS and SOC 2 documents must come from their publishers.

## File tree

```text
compliance-evidence-map/
├── evidence_map/
│   ├── controls.json   the map, easy to edit
│   ├── check.py        finds missing and old evidence
│   └── __main__.py     the command line
├── examples/hospital-portal.json   a fictional register
├── tests/test_evidence.py
├── docs/               diagrams, as images and editable draw.io files
└── LICENSE
```

Run the tests with `python -m pip install pytest` and `python -m pytest`.

## Official sources

| Framework | Source |
|---|---|
| NIST SP 800-53 | [Publication page](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), with NIST's own ISO/IEC 27001:2022 crosswalk |
| FedRAMP | [Consolidated Rules for 2026](https://www.fedramp.gov/2026-06-25-propelling-change-fedramp-launches-consolidated-rules-for-2026/) |
| ISO/IEC 27001 | [ISO](https://www.iso.org/standard/27001) |
| SOC 2 | [AICPA](https://www.aicpa-cima.com) |
| HIPAA | [HHS Security Rule](https://www.hhs.gov/hipaa/for-professionals/security/index.html) |
| PCI DSS | [PCI Security Standards Council](https://www.pcisecuritystandards.org) |

## Related projects

Several of these produce evidence you can register here:

- [dr-readiness-kit](https://github.com/shankarajan/dr-readiness-kit): backup-restore
- [agent-identity-register](https://github.com/shankarajan/agent-identity-register): access-review, for AI agents
- [aws-security-guardrails](https://github.com/shankarajan/aws-security-guardrails) and [azure-policy-guardrails](https://github.com/shankarajan/azure-policy-guardrails): secure-configuration
- [enterprise-ops-skills](https://github.com/shankarajan/enterprise-ops-skills): review evidence with Claude or Copilot

## Questions and contributions

Corrections to the map are especially welcome. Please say which source you used, and do not paste text from paid standards. Leave out real evidence and anything confidential.

## License and trademarks

[MIT](LICENSE). This is an independent project, not affiliated with or endorsed by any organization named here. Names of standards are trademarks of their owners.
