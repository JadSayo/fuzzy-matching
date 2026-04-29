# fuzzy-matching

This project runs batch fuzzy matching for agency CSV files and writes competency mapping outputs.

## Overview

`fuzzy_match.py` scans an input data folder for agency CSV sets, grouped by agency slug and file type (`course`, `scl`, `document`, `policy`). For each complete agency set, it:

- Loads Source of Truth mappings once from the `Source of Truth/` directory
- Loads agency TSV/CSV inputs for courses, skill checklists, documents, and policies
- Runs fuzzy matching logic (through `fuzzy_match_mindlance`) to map agency items to known competencies/documents
- Writes normalized output mapping files into an output folder at `<output-folder>/<agency-slug>/`
- Prints per-agency match counts and a final processed/skipped summary

## Prerequisites

- Python 3.10+ (or any Python 3 version that supports `dict[str, ...]` type hints)
- The project dependency module `fuzzy_match_mindlance` available in your environment
- Input files placed in the required folders and naming format

## Required Folder Structure

From the project root:

- `<input-folder>/` contains agency input files named:
  - `<agency-slug>-course.csv`
  - `<agency-slug>-scl.csv`
  - `<agency-slug>-document.csv`
  - `<agency-slug>-policy.csv`
- `Source of Truth/` contains:
  - `User Roles, Policies, and Documents Mapping (2) - Skills Checklist Mapping.csv`
  - `User Roles, Policies, and Documents Mapping (2) - Exams and Modules Mapping.csv`
  - `User Roles, Policies, and Documents Mapping (2) - Documents Global Mapping.csv`

## How To Run

From the repo root:

```bash
python3 fuzzy_match.py
```

## Output

The script writes per-agency results under:

- `<output-folder>/<agency-slug>/`

Output files include:

- `competency_mapping_SCL.csv`
- `competency_mapping_Exam.csv`
- `competency_mapping_Module.csv`
- `competency_mapping_Document.csv`
- `competency_mapping_Policy.csv`
