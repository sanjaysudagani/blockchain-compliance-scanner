from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field

Severity = Literal["info", "low", "medium", "high"]


class RuleDefinition(BaseModel):
    id: str
    title: str
    severity: Severity
    description: str
    guidance: str
    type: Literal["presence", "missing_spdx", "outdated_pragma"]
    pattern: str | None = None
    flags: list[str] = Field(default_factory=list)
    minimum_version: str | None = None


class SourceScanRequest(BaseModel):
    path: str
    source: str


class ProjectScanRequest(BaseModel):
    project_name: str = "local-project"
    files: list[SourceScanRequest]


class Finding(BaseModel):
    rule_id: str
    title: str
    severity: Severity
    description: str
    guidance: str
    file_path: str
    line_number: int
    snippet: str


class FileScanResult(BaseModel):
    path: str
    byte_size: int
    contract_names: list[str]
    findings: list[Finding]


class ProjectSummary(BaseModel):
    project_name: str
    scanned_files: int
    total_findings: int
    findings_by_severity: dict[str, int]
    generated_at: str


class ProjectScanResponse(BaseModel):
    summary: ProjectSummary
    files: list[FileScanResult]


class HealthResponse(BaseModel):
    status: str


class ServiceState(BaseModel):
    service: str
    rule_count: int
    max_files_per_scan: int
    max_source_bytes: int
    default_output_directory: str


def build_summary(project_name: str, files: list[FileScanResult]) -> ProjectSummary:
    counts: Counter[str] = Counter()
    for file_result in files:
        for finding in file_result.findings:
            counts[finding.severity] += 1

    return ProjectSummary(
        project_name=project_name,
        scanned_files=len(files),
        total_findings=sum(counts.values()),
        findings_by_severity={
            "info": counts["info"],
            "low": counts["low"],
            "medium": counts["medium"],
            "high": counts["high"],
        },
        generated_at=datetime.now(timezone.utc).isoformat(),
    )
