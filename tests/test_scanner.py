from __future__ import annotations

from pathlib import Path

from app.models import SourceScanRequest
from app.scanner import load_rules, scan_source


def test_risky_fixture_produces_high_severity_findings() -> None:
    rules = load_rules(Path("config/rules.json"))
    source = Path("examples/risky/RiskyVault.sol").read_text(encoding="utf-8")
    result = scan_source(
        SourceScanRequest(path="examples/risky/RiskyVault.sol", source=source),
        rules,
        max_source_bytes=500000,
    )

    rule_ids = {finding.rule_id for finding in result.findings}
    assert "missing-spdx" in rule_ids
    assert "outdated-pragma" in rule_ids
    assert "tx-origin-usage" in rule_ids
    assert "delegatecall-usage" in rule_ids
    assert "selfdestruct-usage" in rule_ids
    assert any(finding.severity == "high" for finding in result.findings)


def test_safe_fixture_avoids_high_severity_findings() -> None:
    rules = load_rules(Path("config/rules.json"))
    source = Path("examples/safe/SafeTreasury.sol").read_text(encoding="utf-8")
    result = scan_source(
        SourceScanRequest(path="examples/safe/SafeTreasury.sol", source=source),
        rules,
        max_source_bytes=500000,
    )

    assert "SafeTreasury" in result.contract_names
    assert all(finding.severity in {"info"} for finding in result.findings)


def test_large_source_is_rejected() -> None:
    rules = load_rules(Path("config/rules.json"))
    oversized_source = "a" * 20

    try:
        scan_source(
            SourceScanRequest(path="Large.sol", source=oversized_source),
            rules,
            max_source_bytes=10,
        )
    except Exception as exc:  # pragma: no cover - exception type is enough here
        assert "too large" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("Expected oversized source to be rejected.")
