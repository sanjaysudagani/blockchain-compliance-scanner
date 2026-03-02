from __future__ import annotations

from pathlib import Path

from fastapi import HTTPException

from app.models import (
    ProjectScanRequest,
    ProjectScanResponse,
    RuleDefinition,
    SourceScanRequest,
    build_summary,
)
from app.scanner import scan_source

IGNORED_DIRECTORIES = {".git", ".venv", "node_modules", "out", "cache", "lib"}


def scan_project(
    request: ProjectScanRequest,
    rules: list[RuleDefinition],
    max_files_per_scan: int,
    max_source_bytes: int,
) -> ProjectScanResponse:
    if len(request.files) == 0:
        raise HTTPException(
            status_code=400, detail="At least one Solidity file is required."
        )
    if len(request.files) > max_files_per_scan:
        raise HTTPException(
            status_code=400,
            detail=f"Too many files supplied. Maximum supported files: {max_files_per_scan}.",
        )

    files = [
        scan_source(file_request, rules, max_source_bytes)
        for file_request in request.files
    ]
    return ProjectScanResponse(
        summary=build_summary(request.project_name, files), files=files
    )


def scan_path(
    project_root: Path,
    project_name: str,
    rules: list[RuleDefinition],
    max_files_per_scan: int,
    max_source_bytes: int,
) -> ProjectScanResponse:
    if not project_root.exists():
        raise FileNotFoundError(f"Input path does not exist: {project_root}")
    if not project_root.is_dir():
        raise NotADirectoryError(f"Input path is not a directory: {project_root}")

    requests: list[SourceScanRequest] = []
    for solidity_file in iter_solidity_files(project_root):
        relative_path = solidity_file.relative_to(project_root).as_posix()
        requests.append(
            SourceScanRequest(
                path=relative_path,
                source=solidity_file.read_text(encoding="utf-8"),
            )
        )

    return scan_project(
        ProjectScanRequest(project_name=project_name, files=requests),
        rules=rules,
        max_files_per_scan=max_files_per_scan,
        max_source_bytes=max_source_bytes,
    )


def iter_solidity_files(project_root: Path):
    for path in sorted(project_root.rglob("*.sol")):
        if any(part in IGNORED_DIRECTORIES for part in path.parts):
            continue
        yield path
