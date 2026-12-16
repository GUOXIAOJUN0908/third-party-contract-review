"""What a keyword search would conclude: the requirement is met if its usual terms appear in one paragraph."""
import re

TERMS = {
    "R01": ["confidential|secret", "integrity|alteration|corruption|damaged"],
    "R02": ["client information", "necessary|only|beyond", "employees|staff|personnel"],
    "R03": ["disclos|passed|release", "third part|outside", "notif|notice|tell"],
    "R04": ["regulator", "audit|inspect"],
    "R05": ["request|asks|call for", "records?|documents", "regulator"],
    "R06": ["terminat|ends|end of", "delete|destroy|erase"],
    "R07": ["client", "terminate|end this agreement|to an end", "notice", "any time|any point|without cause|convenience"],
    "R08": ["terminate|end this agreement", "regulator", "safeguard|protect|compromised"],
    "R09": ["sub-contractor", "notify|inform|consent", "responsible|liable|answers for"],
    "R10": ["incident|breach of security", "24 hours|twenty-four hours|12 hours"],
    "R11": ["continuity|disaster recovery", "test|exercise|rehears"],
    "R12": ["client information", "stored|process|locations", "consent|agreement in advance|approval"],
}


def review(contract):
    paragraphs = [p.lower() for p in re.split(r"\n+", contract)]
    return {r: "met" if any(all(re.search(t, p) for t in terms) for p in paragraphs) else "missing"
            for r, terms in TERMS.items()}
