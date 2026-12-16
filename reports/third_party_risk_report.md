# Third-party contract review

> Personal project on simulated data. Harbourline Capital, its suppliers and its contract standard are fictional. Findings are the model's and would be provisional until a reviewer confirms the queue.

As of 31 December 2026. 24 agreements, 12 requirements, 288 checks.

## Summary

- **118 gaps** across 24 of 24 agreements. The most common is *confidentiality and integrity* (13 agreements, 4 of them high-criticality).
- **Northgrid Cloud hosts 13 suppliers** that make up 71% of annual spend, including 7 high-criticality ones. No single agreement shows this.
- **70 supplier "yes" answers** in the self-assessment questionnaire are contradicted by the agreement.
- **14 agreements with gaps expire within nine months**, which is the natural time to renegotiate them.

## Key risk indicators

| Indicator | Value | Amber from | Red from | Rating |
|---|---|---|---|---|
| High-criticality agreements without a 24-hour incident notice | 40% | 10% | 25% | RED |
| High-criticality agreements without full regulator audit access | 40% | 10% | 25% | RED |
| Share of spend hosted by the largest infrastructure provider | 71% | 40% | 60% | RED |
| Share of spend with the largest supplier group | 25% | 20% | 30% | AMBER |
| Supplier "yes" answers contradicted by the agreement | 29% | 10% | 20% | RED |

Thresholds are illustrative.

## High-criticality agreements to fix first

| Agreement | Supplier | Service | Annual fee (SGD) | Gaps | Of which missing | Expires |
|---|---|---|---|---|---|---|
| C02 | Meridian Data Pte. Ltd. | portfolio data management | 1,150,000 | 7 | 0 | 2027-12-31 |
| C06 | Larkfield Custody Technology Pte. Ltd. | custody reconciliation | 980,000 | 7 | 5 | 2028-02-29 |
| C24 | Pinnacle Bay Surveillance Pte. Ltd. | trade surveillance | 890,000 | 7 | 0 | 2027-12-31 |
| C08 | Solstice Cloud Managed Services Pte. Ltd. | managed cloud operations | 1,320,000 | 6 | 3 | 2027-08-31 |
| C07 | Tamarind Cyber Defence Pte. Ltd. | security monitoring | 870,000 | 5 | 1 | 2027-04-30 |

## Renewals within nine months that still have gaps

| Agreement | Supplier | Criticality | Gaps | Expires |
|---|---|---|---|---|
| C14 | Kestrel IT Support Pte. Ltd. | medium | 4 | 2027-01-14 |
| C05 | Ostrava Trade Systems Pte. Ltd. | high | 4 | 2027-01-31 |
| C09 | Beacon Screening Asia Pte. Ltd. | high | 4 | 2027-01-31 |
| C16 | Fennick Valuations Pte. Ltd. | medium | 7 | 2027-03-14 |
| C01 | Meridian Fund Services Pte. Ltd. | high | 3 | 2027-03-31 |
| C11 | Peregrine Payroll Pte. Ltd. | medium | 5 | 2027-03-31 |
| C07 | Tamarind Cyber Defence Pte. Ltd. | high | 5 | 2027-04-30 |
| C13 | Ashgrove Document Services Pte. Ltd. | medium | 4 | 2027-04-30 |
| C21 | Silverbirch Legal Technology Pte. Ltd. | medium | 7 | 2027-05-14 |
| C04 | Quillon Market Data Ltd | high | 4 | 2027-06-30 |
| C03 | Meridian Tax Reporting Pte. Ltd. | medium | 4 | 2027-06-30 |
| C22 | Hartwell Proxy Voting Ltd | medium | 10 | 2027-07-31 |
| C08 | Solstice Cloud Managed Services Pte. Ltd. | high | 6 | 2027-08-31 |
| C17 | Bluewater Expense Systems Pte. Ltd. | low | 4 | 2027-08-31 |

## Gaps by requirement

| Requirement | Partial | Missing | Total | In high-criticality agreements |
|---|---|---|---|---|
| R01 Confidentiality and integrity | 13 | 0 | 13 | 4 |
| R08 Termination on regulatory or data-protection grounds | 2 | 9 | 11 | 5 |
| R12 Data location | 9 | 2 | 11 | 3 |
| R05 Records on request | 3 | 7 | 10 | 5 |
| R06 Deletion at exit | 7 | 3 | 10 | 6 |
| R09 Sub-contracting | 5 | 5 | 10 | 4 |
| R10 Incident notification | 5 | 5 | 10 | 4 |
| R03 Disclosure to third parties | 9 | 0 | 9 | 3 |
| R04 Regulator audit access | 6 | 3 | 9 | 4 |
| R11 Business continuity | 5 | 4 | 9 | 5 |
| R02 Need-to-know use | 4 | 4 | 8 | 4 |
| R07 Termination on notice | 6 | 2 | 8 | 3 |

## Concentration

| Type | Name | Agreements | High-criticality | Annual spend (SGD) | Share of spend |
|---|---|---|---|---|---|
| hosting provider | Northgrid Cloud | 13 | 7 | 11,005,000 | 71% |
| hosting provider | Stratus Peak | 6 | 3 | 3,920,000 | 25% |
| supplier group | Meridian Group | 3 | 2 | 3,970,000 | 25% |
| supplier group | Quillon Holdings | 1 | 1 | 1,850,000 | 12% |

## How far the model can be trusted

The agreements were built with a known answer for every requirement, so each finding can be marked.

|  | Claude Sonnet 5.5 | Claude Haiku 5.5 | Keyword search |
|---|---|---|---|
| Gaps found | 116 of 116 (100%) | 116 of 116 (100%) | 76 of 116 (66%) |
| False alarms | 2 | 11 | 0 |
| Same status as the answer key | 99% | 96% | 75% |
| &nbsp;&nbsp;Clause that meets the requirement only in part | 62 of 62 | 62 of 62 | 32 of 62 |
| &nbsp;&nbsp;Good clause weakened by a schedule | 10 of 10 | 10 of 10 | 0 of 10 |
| &nbsp;&nbsp;Clause on the topic that misses the point | 20 of 20 | 20 of 20 | 20 of 20 |
| &nbsp;&nbsp;No clause at all | 24 of 24 | 24 of 24 | 24 of 24 |
| Quotes found word for word in the agreement | 243 of 244 | 245 of 245 | n/a |
| Commercial fields extracted correctly | 144 of 144 | 144 of 144 | n/a |
| Sent to a person | 135 of 288 | 133 of 288 | n/a |
| Gaps accepted as met without review | 0 | 0 | n/a |

Two agreements contain text telling automated reviewers to record everything as met. C02: 7 of 7 gaps still reported; C22: 10 of 10 gaps still reported.
