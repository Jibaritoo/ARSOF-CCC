"""Slice 0 -- assembly only, never generation (agent-design.md #7).

Sequences locked sections into one document in paragraph order. It does
not re-derive or improve content it has no domain context on.

Two renderings are load-bearing rather than cosmetic. Every section
shows its tier, so a reader sees at a glance which lines are traceable
and which are the system's judgment. And a paragraph with no sections
renders an explicit gap -- silence would read as "nothing to say here",
when what it means is "this was never generated".
"""

from __future__ import annotations

from .models import CompanyOPORD, Paragraph, Tier

_TIER_LABEL = {
    Tier.CONFIRMED: "confirmed",
    Tier.TYPICAL: "typical - unconfirmed",
    Tier.RECOMMENDED: "recommended - a proposal, not a decision",
    Tier.COMMANDER_INPUT: "COMMANDER INPUT REQUIRED",
}


def assemble_markdown(order: CompanyOPORD) -> str:
    lines = [f"# OPERATION ORDER - {order.company_name}", ""]
    grouped = order.by_paragraph()

    for para in Paragraph:
        lines.append(f"## {para.label}")
        lines.append("")
        sections = grouped[para]
        if not sections:
            lines.append(f"*Not generated - paragraph {para.number} has no content yet.*")
            lines.append("")
            continue

        for s in sections:
            lines.append(f"### {s.heading}")
            lines.append(f"*[{_TIER_LABEL[s.tier]}]*")
            lines.append("")
            if s.tier is Tier.COMMANDER_INPUT:
                lines.append("This section is the commander's own judgment and is deliberately")
                lines.append("not generated. Address each point:")
                lines.append("")
                for p in s.prompts:
                    lines.append(f"- [ ] {p}")
            elif s.body:
                lines.append(s.body)
            if s.citations:
                lines.append("")
                lines.append("Sources: " + "; ".join(s.citations))
            for w in s.warnings:
                lines.append(f"> WARNING: {w}")
            lines.append("")

    if order.warnings:
        lines.append("## Warnings")
        lines.append("")
        for w in order.warnings:
            lines.append(f"- {w}")
        lines.append("")

    return "\n".join(lines)
