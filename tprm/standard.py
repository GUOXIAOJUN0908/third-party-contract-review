"""The contract standard each agreement is reviewed against.

Harbourline Capital is fictional, and so is its standard. Requirements R01 to R09 paraphrase the contract terms
in MAS Notice 658 (Management of Outsourced Relevant Services, 11 December 2023), which applies to banks in
Singapore and is used here only as a public, realistic benchmark. R10 to R12, and the second element of R07 and
R09, are the fictional firm's own rules.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Requirement:
    id: str
    title: str
    a: str
    b: str
    note: str
    source: str


STANDARD = [
    Requirement("R01", "Confidentiality and integrity",
                "The supplier must protect the confidentiality of Client Information in its custody.",
                "The supplier must protect the integrity of that information (against unauthorised change, corruption or loss).",
                "", "Notice 658, 7.1(a)"),
    Requirement("R02", "Need-to-know use",
                "The supplier may access and use Client Information only as far as necessary to provide the services.",
                "The same limit applies to the supplier's employees.",
                "Any permitted use beyond the services undermines element (a).", "Notice 658, 7.1(b)"),
    Requirement("R03", "Disclosure to third parties",
                "The supplier must not disclose Client Information to third parties unless compelled by law.",
                "If compelled, the supplier must notify the client as soon as practicable, where the law permits.",
                "", "Notice 658, 7.1(c)"),
    Requirement("R04", "Regulator audit access",
                "The regulator, or an auditor it appoints, may audit the supplier.",
                "The audit right covers the supplier's books, systems and premises.",
                "An audit of the supplier's own accounts does not count.", "Notice 658, 7.1(d)"),
    Requirement("R05", "Records on request",
                "On the client's request, the supplier must provide records, documents, reports or information about the services.",
                "They must be provided to the client or to the regulator (or persons they appoint), as requested.",
                "Routine reports that the supplier chooses to issue do not count, nor does an audit right on its own.",
                "Notice 658, 7.1(e)"),
    Requirement("R06", "Deletion at exit",
                "When the agreement ends, the supplier must delete, destroy or make unusable all Client Information.",
                "This must happen as soon as possible; a fixed limit of 30 days or less also satisfies this element.",
                "", "Notice 658, 7.1(f)"),
    Requirement("R07", "Termination on notice",
                "The client may terminate without cause by giving notice.",
                "The right is available at any time and the notice period is 90 days or less.",
                "A right to terminate for breach does not count.", "Notice 658, 7.1(g)(i); 90 days is an internal rule"),
    Requirement("R08", "Termination on regulatory or data-protection grounds",
                "The client may terminate if the regulator directs it to.",
                "The client may terminate if the supplier or a sub-contractor fails to safeguard Client Information.",
                "The ground must be stated. A general right to terminate on notice or for material breach does not count.",
                "Notice 658, 7.1(g)(ii)-(iii)"),
    Requirement("R09", "Sub-contracting",
                "The supplier must notify the client in writing before, or within a reasonable time of, engaging a "
                "sub-contractor (a duty to obtain prior consent also counts).",
                "The supplier remains responsible for its sub-contractors' work.",
                "Naming an existing provider in the agreement is not a duty to notify.",
                "Notice 658, 6.3(a); responsibility is an internal rule"),
    Requirement("R10", "Incident notification",
                "The supplier must notify the client of security incidents affecting Client Information or the services.",
                "Notification must be made within 24 hours of the supplier becoming aware.",
                "", "Internal rule"),
    Requirement("R11", "Business continuity",
                "The supplier must maintain a business continuity or disaster recovery plan for the services.",
                "The supplier must test the plan at least every 12 months and share the results with the client.",
                "Availability targets do not count.", "Internal rule"),
    Requirement("R12", "Data location",
                "The agreement names the countries where Client Information is stored or processed.",
                "Any change of country needs the client's prior written consent.",
                "The supplier's office locations do not count.", "Internal rule"),
]

IDS = [r.id for r in STANDARD]
TITLES = {r.id: r.title for r in STANDARD}
STATUSES = ["met", "partial", "missing"]

RULES = """\
- met: both elements (a) and (b) are in the agreement, with nothing elsewhere in it that weakens them.
- partial: at least one element is present, but the other is absent, or an element is weakened by a condition
  (for example, it depends on the supplier's consent or discretion) or by another clause or schedule.
- missing: neither element is present."""


def as_text():
    out = []
    for r in STANDARD:
        out.append(f"{r.id} {r.title}\n  (a) {r.a}\n  (b) {r.b}" + (f"\n  Note: {r.note}" if r.note else ""))
    return "\n".join(out)
