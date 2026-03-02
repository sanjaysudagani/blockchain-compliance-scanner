from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi import HTTPException

from app.models import FileScanResult, Finding, RuleDefinition, SourceScanRequest

PRAGMA_PATTERN = re.compile(r"pragma\s+solidity\s+([^;]+);")
VERSION_PATTERN = re.compile(r"(\d+)\.(\d+)\.(\d+)")
CONTRACT_PATTERN = re.compile(
    r"\b(contract|interface|library)\s+([A-Za-z_][A-Za-z0-9_]*)"
)
SPDX_PATTERN = re.compile(r"^\s*(//|/\*)\s*SPDX-License-Identifier:", re.MULTILINE)
SEVERITY_ORDER = {"info": 0, "low": 1, "medium": 2, "high": 3}


def load_rules(rules_path: Path) -> list[RuleDefinition]:
    with rules_path.open("r", encoding="utf-8") as handle:
        raw_rules = json.load(handle)
    return [RuleDefinition.model_validate(rule) for rule in raw_rules]


def scan_source(
    request: SourceScanRequest,
    rules: list[RuleDefinition],
    max_source_bytes: int,
) -> FileScanResult:
    source_bytes = request.source.encode("utf-8")
    if len(source_bytes) > max_source_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"Source file is too large: {request.path}. Maximum supported bytes: {max_source_bytes}.",
        )

    findings: list[Finding] = []
    lines = request.source.splitlines()

    for rule in rules:
        findings.extend(apply_rule(rule, request.path, request.source, lines))

    findings.sort(
        key=lambda item: (
            SEVERITY_ORDER[item.severity],
            item.file_path,
            item.line_number,
        )
    )
    findings.reverse()

    return FileScanResult(
        path=request.path,
        byte_size=len(source_bytes),
        contract_names=extract_contract_names(request.source),
        findings=findings,
    )


def apply_rule(
    rule: RuleDefinition,
    path: str,
    source: str,
    lines: list[str],
) -> list[Finding]:
    if rule.type == "missing_spdx":
        if SPDX_PATTERN.search(source):
            return []
        return [
            Finding(
                rule_id=rule.id,
                title=rule.title,
                severity=rule.severity,
                description=rule.description,
                guidance=rule.guidance,
                file_path=path,
                line_number=1,
                snippet=(lines[0].strip() if lines else ""),
            )
        ]

    if rule.type == "outdated_pragma":
        return scan_pragma_rule(rule, path, source, lines)

    if rule.type == "presence" and rule.pattern:
        flags = 0
        for flag in rule.flags:
            flags |= getattr(re, flag.upper(), 0)
        pattern = re.compile(rule.pattern, flags)
        findings: list[Finding] = []
        used_lines: set[int] = set()
        for match in pattern.finditer(source):
            line_number = source.count("\n", 0, match.start()) + 1
            if line_number in used_lines:
                continue
            used_lines.add(line_number)
            findings.append(
                Finding(
                    rule_id=rule.id,
                    title=rule.title,
                    severity=rule.severity,
                    description=rule.description,
                    guidance=rule.guidance,
                    file_path=path,
                    line_number=line_number,
                    snippet=get_line(lines, line_number),
                )
            )
        return findings

    return []


def scan_pragma_rule(
    rule: RuleDefinition,
    path: str,
    source: str,
    lines: list[str],
) -> list[Finding]:
    pragma_match = PRAGMA_PATTERN.search(source)
    if pragma_match is None:
        return [
            Finding(
                rule_id=rule.id,
                title=rule.title,
                severity=rule.severity,
                description=rule.description,
                guidance=rule.guidance,
                file_path=path,
                line_number=1,
                snippet=(lines[0].strip() if lines else ""),
            )
        ]

    version_match = VERSION_PATTERN.search(pragma_match.group(1))
    if version_match is None or rule.minimum_version is None:
        return []

    found_version = tuple(int(part) for part in version_match.groups())
    minimum_version = tuple(int(part) for part in rule.minimum_version.split("."))
    if found_version >= minimum_version:
        return []

    line_number = source.count("\n", 0, pragma_match.start()) + 1
    return [
        Finding(
            rule_id=rule.id,
            title=rule.title,
            severity=rule.severity,
            description=f"{rule.description} Found pragma version {'.'.join(version_match.groups())}.",
            guidance=rule.guidance,
            file_path=path,
            line_number=line_number,
            snippet=get_line(lines, line_number),
        )
    ]


def extract_contract_names(source: str) -> list[str]:
    return [match.group(2) for match in CONTRACT_PATTERN.finditer(source)]


def get_line(lines: list[str], line_number: int) -> str:
    if 1 <= line_number <= len(lines):
        return lines[line_number - 1].strip()
    return ""
