from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_rules_endpoint_returns_rules() -> None:
    response = client.get("/rules")
    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, list)
    assert len(payload) >= 5


def test_scan_source_endpoint_returns_findings() -> None:
    risky_source = Path("examples/risky/RiskyVault.sol").read_text(encoding="utf-8")
    response = client.post(
        "/scan/source",
        json={"path": "RiskyVault.sol", "source": risky_source},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["path"] == "RiskyVault.sol"
    assert len(payload["findings"]) >= 1


def test_scan_project_endpoint_returns_summary() -> None:
    risky_source = Path("examples/risky/RiskyVault.sol").read_text(encoding="utf-8")
    safe_source = Path("examples/safe/SafeTreasury.sol").read_text(encoding="utf-8")
    response = client.post(
        "/scan/project",
        json={
            "project_name": "examples",
            "files": [
                {"path": "RiskyVault.sol", "source": risky_source},
                {"path": "SafeTreasury.sol", "source": safe_source},
            ],
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["summary"]["scanned_files"] == 2
    assert payload["summary"]["total_findings"] >= 1
