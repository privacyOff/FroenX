# Phase 1: Evidence handling and integrity verification

## Objective
Establish safe registration of existing .dd and .raw images, read-only random access, and reproducible SHA-256 hashing. Partition parsing and recovery are not part of this phase.

## In scope
1. Validate an existing regular file with a .dd or .raw extension.
2. Open source evidence in binary read-only mode.
3. Expose random-access reads through ImageSource.
4. Calculate SHA-256 with streaming reads and a 4 MiB default chunk.
5. Compare a calculated digest with a registered digest.
6. Represent evidence using an application-owned model.
7. Test invalid paths, unsupported extensions, invalid read arguments, closed sources, repeatability and source immutability.

## Out of scope
Physical acquisition, E01/AFF4, partition/filesystem analysis, deleted-file detection/recovery, carving, SQLite persistence, audit logging, GUI and report generation.

## Contracts
### FileImageSource
- Accept .dd and .raw extensions case-insensitively.
- Resolve the path and require an existing regular file.
- Open only in binary read mode.
- Expose no write, truncate or delete operations.
- read_at(offset, size) uses byte offsets and returns up to size bytes.
- Reject negative or non-integer offsets and sizes.
- Serialize seek/read operations on its shared file handle.
- Support explicit close and context-manager use.

### HashService
- Default chunk size is 4 MiB.
- Use hashlib.sha256 and return lowercase 64-character hexadecimal digests.
- Process data in bounded-memory chunks.
- Compare registered and calculated hashes case-insensitively.

## Integrity workflow for later integration
1. Register evidence and calculate its initial SHA-256.
2. Persist the digest with evidence metadata.
3. Before each analysis run, recalculate the source image SHA-256.
4. Compare it with the registered digest.
5. On mismatch, record an integrity failure and stop analysis.
6. On match, permit the analysis pipeline to proceed.

Persistence and audit steps are later work. The Phase 1 primitives do not yet enforce the full pre-analysis gate.

## Verification on Windows PowerShell
    py -3.11 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    pip install -r requirements-dev.txt
    python -m pytest

## Exit criteria
- All Phase 1 tests pass on Windows 10/11 with CPython 3.11.
- Source images are opened read-only.
- Hashing uses bounded-memory streaming.
- Evidence metadata retains source path, size, format and SHA-256.
- No recovery or acquisition functionality is claimed.

## Known limitation
Evidence records are not yet persisted and the pre-analysis hash check is not yet wired into an analysis service. Do not mark Phase 1 complete until implementation and testing support that claim.
