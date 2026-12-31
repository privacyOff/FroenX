# ForenX architecture overview

ForenX follows a layered architecture:

1. GUI: PySide6 presentation and user interaction.
2. Application services: case, analysis and recovery orchestration.
3. Forensic core: image access, hashing, partition/filesystem analysis, detection, recovery and validation.
4. Persistence: SQLite connection, schema, repositories and audit trail.
5. Reporting: HTML/Jinja2 and PDF/ReportLab generated from persisted records.

The GUI must not implement forensic algorithms, directly call Pytsk3 or execute raw SQL. Core modules must remain independent of PySide6. Long-running work must run outside the Qt UI thread and communicate progress through worker signals.

Source evidence is always read-only. Recovered outputs are written to a separate destination. Application-owned models are used at layer boundaries instead of passing raw Pytsk3 objects through the application.
