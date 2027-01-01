import re
from dataclasses import dataclass


@dataclass
class Memory:
    text: str
    witnesses: list
    keywords: str = ""


def change(value, delta, step=3):
    """Relationship moves slowly and stays within 0-100."""
    delta = max(-step, min(step, delta))
    return max(0, min(100, value + delta))


def knowledge_block(memories, present):
    lines = []
    for m in memories:
        knows = [n for n in present if n in m.witnesses]
        if knows:
            lines.append(f"- {m.text} (known only to: {', '.join(knows)})")
    if not lines:
        return ""
    return (
        "\nPast facts:\n"
        + "\n".join(lines)
        + "\nA character not listed for a fact must not know or mention it."
    )


def relationship_block(relations, present):
    lines = [
        f"- {n}: love {love}/100, hate {hate}/100"
        for n, (love, hate) in relations.items()
        if n in present
    ]
    return "\nRelationships:\n" + "\n".join(lines) if lines else ""


def relevant(memories, text):
    return [m for m in memories if m.keywords and re.search(m.keywords, text, re.I)]
