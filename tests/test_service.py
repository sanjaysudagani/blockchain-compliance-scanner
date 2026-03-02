from __future__ import annotations

from pathlib import Path

from app.scanner import load_rules
from app.service import scan_path, scan_project
from app.models import ProjectScanRequest, SourceScanRequest


def test_scan_path_reads_example_directory() -> None:
    rules = load_rules(Path("config/rules.json"))
    result = scan_path(
        project_root=Path("examples"),
        project_name="examples",
        rules=rules,
        max_files_per_scan=50,
        max_source_bytes=500000,
    )

    assert result.summary.scanned_files == 2
    assert result.summary.total_findings >= 1


def test_scan_project_counts_findings_by_severity() -> None:
    rules = load_rules(Path("config/rules.json"))
    risky_source = Path("examples/risky/RiskyVault.sol").read_text(encoding="utf-8")
    result = scan_project(
        request=ProjectScanRequest(
            project_name="risky-only",
            files=[SourceScanRequest(path="RiskyVault.sol", source=risky_source)],
        ),
        rules=rules,
        max_files_per_scan=10,
        max_source_bytes=500000,
    )

    assert result.summary.scanned_files == 1
    assert result.summary.findings_by_severity["high"] >= 1
