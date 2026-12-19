"""Smart PRD Generator.

Turns raw stakeholder interview notes into a structured Product Requirements
Document (PRD) in Markdown, using simple rule-based text classification.

Notes format (one statement per line, speaker prefix optional):
    Priya (Sales): We must export reports to PDF.
    Should the dashboard support mobile?

Usage:
    python prd_generator.py notes.txt --title "Sales Dashboard" -o prd.md
"""
import argparse
import re
import sys
from dataclasses import dataclass, field

SPEAKER_RE = re.compile(r"^\s*([A-Za-z][\w .'-]*?)\s*(?:\(([^)]+)\))?\s*:\s+(.*\S)\s*$")

GOAL_WORDS = ("goal", "objective", "aim", "improve", "reduce", "increase", "speed up")
CONSTRAINT_WORDS = ("deadline", "budget", "by q", "cannot", "can't", "limit", "only", "before ", "no more than")
REQUIREMENT_WORDS = ("must", "should", "could", "need", "needs", "want", "wants", "require")
PRIORITY_RULES = (
    ("High", ("must", "required", "critical", "need to", "needs to")),
    ("Medium", ("should", "want", "wants", "need", "needs")),
    ("Low", ("could", "nice to have", "maybe")),
)


@dataclass
class Statement:
    text: str
    speaker: str | None = None
    role: str | None = None


@dataclass
class ParsedNotes:
    goals: list = field(default_factory=list)
    requirements: list = field(default_factory=list)  # (Statement, priority)
    constraints: list = field(default_factory=list)
    questions: list = field(default_factory=list)
    stakeholders: dict = field(default_factory=dict)  # name -> role


def parse_line(line):
    """Return a Statement for a non-empty line, or None for blank lines."""
    if not line.strip():
        return None
    match = SPEAKER_RE.match(line)
    if match:
        name, role, text = match.groups()
        return Statement(text.strip(), name.strip(), role.strip() if role else None)
    return Statement(line.strip())


def priority_of(text):
    lowered = text.lower()
    for label, words in PRIORITY_RULES:
        if any(w in lowered for w in words):
            return label
    return "Medium"


def classify(statement):
    """Return one category: question, constraint, goal, requirement or note."""
    text = statement.text.lower()
    if text.endswith("?"):
        return "question"
    if any(w in text for w in CONSTRAINT_WORDS):
        return "constraint"
    if any(w in text for w in GOAL_WORDS):
        return "goal"
    if any(re.search(rf"\b{w}\b", text) for w in REQUIREMENT_WORDS):
        return "requirement"
    return "note"


def parse_notes(raw):
    if not raw or not raw.strip():
        raise ValueError("notes are empty")
    parsed = ParsedNotes()
    for line in raw.splitlines():
        statement = parse_line(line)
        if statement is None:
            continue
        if statement.speaker:
            parsed.stakeholders.setdefault(statement.speaker, statement.role or "Not stated")
        category = classify(statement)
        if category == "question":
            parsed.questions.append(statement)
        elif category == "constraint":
            parsed.constraints.append(statement)
        elif category == "goal":
            parsed.goals.append(statement)
        elif category == "requirement":
            parsed.requirements.append((statement, priority_of(statement.text)))
    return parsed


def _source(statement):
    return f" _(source: {statement.speaker})_" if statement.speaker else ""


def render_prd(parsed, title):
    out = [f"# PRD: {title}", ""]
    out += ["## Goals", ""]
    out += [f"- {s.text}{_source(s)}" for s in parsed.goals] or ["- None captured; confirm with stakeholders."]
    out += ["", "## Stakeholders", ""]
    if parsed.stakeholders:
        out += ["| Name | Role |", "| --- | --- |"]
        out += [f"| {n} | {r} |" for n, r in parsed.stakeholders.items()]
    else:
        out += ["- No named stakeholders in the notes."]
    out += ["", "## Functional Requirements", ""]
    if parsed.requirements:
        out += ["| ID | Requirement | Priority | Source |", "| --- | --- | --- | --- |"]
        for i, (s, prio) in enumerate(parsed.requirements, 1):
            out.append(f"| FR-{i:02d} | {s.text} | {prio} | {s.speaker or '-'} |")
    else:
        out += ["- None captured; confirm with stakeholders."]
    out += ["", "## Constraints", ""]
    out += [f"- {s.text}{_source(s)}" for s in parsed.constraints] or ["- None captured."]
    out += ["", "## Open Questions", ""]
    out += [f"- [ ] {s.text}{_source(s)}" for s in parsed.questions] or ["- None captured."]
    return "\n".join(out) + "\n"


def generate_prd(raw_notes, title="Untitled Product"):
    return render_prd(parse_notes(raw_notes), title)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Generate a PRD from interview notes")
    parser.add_argument("notes_file")
    parser.add_argument("--title", default="Untitled Product")
    parser.add_argument("-o", "--output", help="write to this file instead of the console")
    args = parser.parse_args(argv)
    try:
        with open(args.notes_file, encoding="utf-8") as fh:
            prd = generate_prd(fh.read(), args.title)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(prd)
    else:
        print(prd)
    return 0


if __name__ == "__main__":
    sys.exit(main())
