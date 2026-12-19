import pytest

from prd_generator import (
    classify,
    generate_prd,
    main,
    parse_line,
    parse_notes,
    priority_of,
)

SAMPLE = open("sample_notes.txt", encoding="utf-8").read()


def test_parse_line_with_speaker_and_role():
    s = parse_line("Priya (Sales): We must export PDFs.")
    assert (s.speaker, s.role, s.text) == ("Priya", "Sales", "We must export PDFs.")


def test_parse_line_without_speaker_and_blank():
    assert parse_line("We need search.").speaker is None
    assert parse_line("   ") is None


@pytest.mark.parametrize(
    "text,expected",
    [
        ("Should it work on mobile?", "question"),
        ("The budget is limited to Q3.", "constraint"),
        ("Our goal is to reduce errors.", "goal"),
        ("The app must export PDFs.", "requirement"),
        ("We met on Tuesday.", "note"),
    ],
)
def test_classify(text, expected):
    assert classify(parse_line(text)) == expected


@pytest.mark.parametrize(
    "text,expected",
    [("It must export", "High"), ("We should filter", "Medium"), ("It could use dark mode", "Low"), ("Plain", "Medium")],
)
def test_priority(text, expected):
    assert priority_of(text) == expected


def test_parse_notes_groups_sample():
    parsed = parse_notes(SAMPLE)
    assert len(parsed.goals) == 1
    assert len(parsed.requirements) == 5
    assert len(parsed.constraints) == 1
    assert len(parsed.questions) == 1
    assert parsed.stakeholders == {"Priya": "Sales Manager", "Arun": "Operations", "Meena": "Marketing"}


def test_generated_prd_has_all_sections_and_ids():
    prd = generate_prd(SAMPLE, "Sales Dashboard")
    for heading in ("# PRD: Sales Dashboard", "## Goals", "## Stakeholders",
                    "## Functional Requirements", "## Constraints", "## Open Questions"):
        assert heading in prd
    assert "FR-01" in prd and "FR-05" in prd
    assert "| High |" in prd


def test_empty_notes_raise():
    with pytest.raises(ValueError):
        parse_notes("   \n ")


def test_missing_sections_are_flagged():
    prd = generate_prd("We met on Tuesday.")
    assert "None captured" in prd


def test_cli_writes_file_and_handles_missing_file(tmp_path, capsys):
    out = tmp_path / "prd.md"
    assert main(["sample_notes.txt", "--title", "Demo", "-o", str(out)]) == 0
    assert "# PRD: Demo" in out.read_text(encoding="utf-8")
    assert main(["does_not_exist.txt"]) == 1
    assert "error" in capsys.readouterr().err
