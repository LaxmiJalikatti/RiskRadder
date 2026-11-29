
"""
text_output.py
Builds the plain-text version of the analysis report.
Includes ML-based risk findings and possible vague clauses.
"""

from datetime import datetime

from modules.recommender import add_guidance

SEVERITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}
LINE = "-" * 56


def build_text_report(result, source_name="Pasted text"):
    if "summary" not in result:
        add_guidance(result)

    counts = result["severity_counts"]

    lines = [
        "RISKRADDER - TERMS AND CONDITIONS RISK ANALYSIS",
        "=" * 56,
        f"Document : {source_name}",
        f"Date     : {datetime.now():%d %B %Y, %I:%M %p}",
        f"Clauses analysed: {result['total_clauses']}",
        "",
        f"OVERALL RISK SCORE: {result['score']}/100 ({result['level']} risk)",
        f"High: {counts['High']}   Medium: {counts['Medium']}   Low: {counts['Low']}",
        "",
        result["summary"],
    ]

    if result["overall_advice"]:
        lines.append(result["overall_advice"])

    # New section: possible vague clauses
    vague_clauses = result.get("vague_clauses", [])

    lines.extend([
        "",
        LINE,
        "POSSIBLE VAGUE CLAUSES",
        LINE,
    ])

    if vague_clauses:
        lines.append(
            f"Found {len(vague_clauses)} clause(s) containing potentially vague wording."
        )

        for clause in vague_clauses:
            lines.append("")
            lines.append(f"Clause {clause['id']}: {clause['original']}")

            for match in clause["matches"]:
                lines.append(
                    f"  - {match['category']}: {match['phrase']}"
                )

            lines.append(f"  Explanation: {clause['reason']}")

    else:
        lines.append("No potentially vague wording was detected.")

    # Existing ML-based flagged clauses
    ordered = sorted(
        result["flagged"],
        key=lambda item: (
            SEVERITY_ORDER[item["severity"]],
            item["id"],
        ),
    )

    for item in ordered:
        lines.append("")
        lines.append(LINE)
        lines.append(
            f"[{item['severity'].upper()}] "
            f"{item['category']} (clause {item['id']})"
        )
        lines.append(f"Clause        : {item['original']}")
        lines.append(f"Why it matters: {item['explanation']}")
        lines.append(f"What to do    : {item['recommendation']}")

    lines.append("")
    lines.append(LINE)
    lines.append(result["disclaimer"])

    return "\n".join(lines)
