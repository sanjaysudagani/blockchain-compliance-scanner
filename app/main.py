from __future__ import annotations

import logging

import uvicorn
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

from app.config import get_settings
from app.models import (
    HealthResponse,
    ProjectScanRequest,
    RuleDefinition,
    ServiceState,
    SourceScanRequest,
)
from app.scanner import load_rules, scan_source
from app.service import scan_project

settings = get_settings()
logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))

SCAN_COUNTER = Counter(
    "blockchain_compliance_scans_total",
    "Total compliance scans handled by the service.",
    ["mode"],
)
FINDING_COUNTER = Counter(
    "blockchain_compliance_findings_total",
    "Total findings returned by the service.",
    ["severity"],
)

app = FastAPI(
    title="Blockchain Compliance Scanner",
    description="Scans Solidity source code for governance, compliance, and operational risk patterns.",
    version="1.0.0",
)

rules = load_rules(settings.rules_path)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.get("/state", response_model=ServiceState)
def state() -> ServiceState:
    return ServiceState(
        service="blockchain-compliance-scanner",
        rule_count=len(rules),
        max_files_per_scan=settings.max_files_per_scan,
        max_source_bytes=settings.max_source_bytes,
        default_output_directory=str(settings.default_output_directory),
    )


@app.get("/rules", response_model=list[RuleDefinition])
def list_rules() -> list[RuleDefinition]:
    return rules


@app.post("/scan/source")
def scan_single_source(request: SourceScanRequest) -> dict[str, object]:
    SCAN_COUNTER.labels(mode="source").inc()
    result = scan_source(request, rules, settings.max_source_bytes)
    for finding in result.findings:
        FINDING_COUNTER.labels(severity=finding.severity).inc()
    return result.model_dump()


@app.post("/scan/project")
def scan_project_endpoint(request: ProjectScanRequest) -> dict[str, object]:
    SCAN_COUNTER.labels(mode="project").inc()
    result = scan_project(
        request=request,
        rules=rules,
        max_files_per_scan=settings.max_files_per_scan,
        max_source_bytes=settings.max_source_bytes,
    )
    for file_result in result.files:
        for finding in file_result.findings:
            FINDING_COUNTER.labels(severity=finding.severity).inc()
    return result.model_dump()


@app.get("/metrics")
def metrics() -> PlainTextResponse:
    return PlainTextResponse(
        generate_latest().decode("utf-8"), media_type=CONTENT_TYPE_LATEST
    )


if __name__ == "__main__":
    uvicorn.run(app, host=settings.api_host, port=settings.api_port, reload=False)
