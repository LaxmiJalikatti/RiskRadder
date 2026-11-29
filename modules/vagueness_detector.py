
"""
vagueness_detector.py
Identifies potentially vague wording in terms and conditions.
This is a rule-based supporting analysis, separate from ML risk scoring.
"""

VAGUE_PATTERNS = {
    "Unclear purpose": [
        "other purposes",
        "business purposes",
        "various purposes",
        "any purpose",
    ],
    "Unclear timing": [
        "from time to time",
        "at any time",
        "as necessary",
        "when required",
    ],
    "Unclear parties": [
        "third parties",
        "business partners",
        "affiliates",
        "other organizations",
    ],
    "Unclear scope": [
        "including but not limited to",
        "certain information",
        "appropriate measures",
        "as we see fit",
        "in our discretion",
    ],
}


def detect_vague_clauses(clauses):
    """Return clauses containing potentially vague wording."""
    findings = []

    for clause in clauses:
        original = clause["original"]
        text = original.lower()
        matches = []

        for category, phrases in VAGUE_PATTERNS.items():
            for phrase in phrases:
                if phrase in text:
                    matches.append({
                        "category": category,
                        "phrase": phrase,
                    })

        if matches:
            findings.append({
                "id": clause["id"],
                "original": original,
                "matches": matches,
                "reason": (
                    "This clause contains wording that may be unclear "
                    "about its purpose, timing, parties, or scope."
                ),
            })

    return findings
