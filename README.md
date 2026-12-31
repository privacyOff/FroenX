# ForenX

**A Software-Based Digital Forensics Framework for Deleted Data Recovery**

ForenX is a Windows desktop application for read-only analysis of existing `.dd` and `.raw` forensic disk images. Its v1.0 recovery target is deleted-file analysis on NTFS, with JPEG, PNG and PDF file carving as a fallback. It is not a physical disk acquisition tool.

## Project status

The repository is being initialized. Implementation will follow the approved ForenX SRS v1.2, Technical Specification v1.0 and Implementation Blueprint. The first implementation phase establishes read-only evidence access and SHA-256 integrity verification.

## Approved technology baseline

- Windows 10/11, 64-bit
- CPython 3.11.x, 64-bit
- PySide6 6.11.2
- Pytsk3 20260715
- python-magic-standalone 0.4.28
- Jinja2 3.1.6
- ReportLab 5.0.1
- pytest 9.1.1

See `docs/development/phase-1.md` for the Phase 1 implementation plan.

## Forensic safety principles

- Source evidence is opened read-only and never modified by ForenX.
- Evidence SHA-256 is verified before analysis; an integrity mismatch stops analysis.
- Recovered artifacts are written outside source evidence.
- A deleted-file candidate is not proof of successful recovery.
- Implementation claims are made only after inspection and testing.
