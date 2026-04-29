#!/usr/bin/env python3
"""
Batch fuzzy matching for all agencies under batch3/.

Input naming: <agency-slug>-course.csv, -scl.csv, -document.csv, -policy.csv
(tab-separated, same as Mindlance).

Outputs per agency: batch3/out/<agency-slug>/competency_mapping_*.csv
"""

import os
import re

import fuzzy_match_mindlance as fm

BATCH_DIR = "batch3"
OUT_ROOT = "out"
REQUIRED_TYPES = ("course", "scl", "document", "policy")
FILE_RE = re.compile(
    r"^(?P<agency>.+)-(?P<kind>course|scl|document|policy)\.csv$",
    re.IGNORECASE,
)


def discover_agencies(batch_root: str) -> dict[str, dict[str, str]]:
    """Return agency_slug -> { kind: absolute_path } for files in batch_root."""
    groups: dict[str, dict[str, str]] = {}
    if not os.path.isdir(batch_root):
        return groups

    for name in os.listdir(batch_root):
        path = os.path.join(batch_root, name)
        if not os.path.isfile(path) or not name.lower().endswith(".csv"):
            continue
        m = FILE_RE.match(name)
        if not m:
            continue
        agency = m.group("agency")
        kind = m.group("kind").lower()
        groups.setdefault(agency, {})[kind] = path

    return groups


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    batch_root = os.path.join(root, BATCH_DIR)
    sot = os.path.join(root, "Source of Truth")

    scl_sot_file = os.path.join(
        sot,
        "User Roles, Policies, and Documents Mapping (2) - Skills Checklist Mapping.csv",
    )
    exam_module_sot_file = os.path.join(
        sot,
        "User Roles, Policies, and Documents Mapping (2) - Exams and Modules Mapping.csv",
    )
    document_sot_file = os.path.join(
        sot,
        "User Roles, Policies, and Documents Mapping (2) - Documents Global Mapping.csv",
    )

    groups = discover_agencies(batch_root)
    if not groups:
        print(f"No matching *-{{course,scl,document,policy}}.csv files under {batch_root}")
        return

    print("Loading Source of Truth mappings (once)...")
    scl_sot = fm.load_scl_source_of_truth(scl_sot_file)
    exam_sot, module_sot = fm.load_exam_module_source_of_truth(exam_module_sot_file)
    doc_sot = fm.load_document_source_of_truth(document_sot_file)
    print(f"  SCL SOT: {len(scl_sot)}, Exam: {len(exam_sot)}, Module: {len(module_sot)}, Doc: {len(doc_sot)}")

    fieldnames = [
        "Source ID",
        "Source Title",
        "Matched ID",
        "Matched Name",
        "Match Score",
        "Match Type",
    ]
    doc_fieldnames = [
        "Source ID",
        "Source Title",
        "Matched Name",
        "Match Score",
        "Match Type",
    ]

    out_base = os.path.join(batch_root, OUT_ROOT)
    os.makedirs(out_base, exist_ok=True)

    agencies_sorted = sorted(groups.keys())
    processed = 0
    skipped = 0

    for agency in agencies_sorted:
        files = groups[agency]
        missing = [k for k in REQUIRED_TYPES if k not in files]
        if missing:
            print(f"\n[skip] {agency}: missing {', '.join(missing)}")
            skipped += 1
            continue

        course_file = files["course"]
        scl_file = files["scl"]
        document_file = files["document"]
        policy_file = files["policy"]

        agency_out = os.path.join(out_base, agency)
        os.makedirs(agency_out, exist_ok=True)

        print(f"\n{'='*60}")
        print(f"Agency: {agency}")
        print(f"  course:   {os.path.basename(course_file)}")
        print(f"  out:      {agency_out}")

        course_entries = fm.load_tsv(course_file)
        scl_entries = fm.load_tsv(scl_file)
        document_entries = fm.load_tsv(document_file)
        policy_entries = fm.load_tsv(policy_file)
        print(
            f"  loaded: {len(course_entries)} courses, {len(scl_entries)} SCL, "
            f"{len(document_entries)} docs, {len(policy_entries)} policies"
        )

        results_scl, results_exam, results_module, course_stats = fm.process_courses(
            course_entries, scl_entries, scl_sot, exam_sot, module_sot
        )
        results_doc, doc_stats = fm.process_documents(document_entries, doc_sot)
        results_policy = fm.process_policies(policy_entries)

        output_scl = os.path.join(agency_out, "competency_mapping_SCL.csv")
        output_exam = os.path.join(agency_out, "competency_mapping_Exam.csv")
        output_module = os.path.join(agency_out, "competency_mapping_Module.csv")
        output_document = os.path.join(agency_out, "competency_mapping_Document.csv")
        output_policy = os.path.join(agency_out, "competency_mapping_Policy.csv")

        fm.write_results(output_scl, results_scl, fieldnames)
        fm.write_results(output_exam, results_exam, fieldnames)
        fm.write_results(output_module, results_module, fieldnames)
        fm.write_results(output_document, results_doc, doc_fieldnames)
        fm.write_results(output_policy, results_policy, doc_fieldnames)

        print(
            f"  wrote: SCL {len(results_scl)}, Exam {len(results_exam)}, "
            f"Module {len(results_module)}, Doc {len(results_doc)}, Policy {len(results_policy)}"
        )
        for category in ("SCL", "Exam", "Module"):
            c = course_stats[category]
            tot = c["matched"] + c["unmatched"]
            print(f"  {category}: matched {c['matched']}/{tot} (SOT {c['sot']}, fuzzy {c['fuzzy']})")
        print(
            f"  Documents: matched {doc_stats['matched']}/"
            f"{doc_stats['matched'] + doc_stats['unmatched']}"
        )
        processed += 1

    print(f"\n{'='*60}")
    print(f"Done. Processed {processed} agencies, skipped {skipped}.")
    print(f"Output root: {out_base}")


if __name__ == "__main__":
    main()
