# Smart PRD Generator

A Python command-line tool that turns raw stakeholder interview notes into a structured Product Requirements Document (PRD) in Markdown.

## Problem
Interview notes are unstructured, so writing requirement documents by hand takes time and leads to rework between business and engineering teams.

## What it does
- Reads notes with one statement per line, with an optional `Name (Role):` prefix
- Classifies each line as a goal, requirement, constraint, open question or general note
- Assigns a priority (High, Medium or Low) from wording such as "must", "should" and "could"
- Numbers requirements (FR-01, FR-02, ...) and credits the person who raised each one
- Builds a stakeholder table from the speakers
- Flags empty sections so gaps are visible

## Run it
```bash
python prd_generator.py sample_notes.txt --title "Sales Dashboard" -o prd.md
```

## Test it
```bash
pip install pytest
pytest -v
```

## How it works
The tool uses simple keyword and pattern rules, with no AI model or external service. That keeps it fast, free and predictable, but it can misclassify unusual wording. Review the output before sharing it.

## Possible next steps
- Use a language model for harder classification
- Export to Word or PDF
- Detect duplicate requirements

## Tech
Python (argparse, re, dataclasses), pytest
