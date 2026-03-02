# Blockchain Compliance Scanner

Production-style Solidity compliance and risk scanner built with Python, Solidity, and DevOps tooling.

This repository gives you a practical way to scan Solidity projects for common governance, compliance, and operational risk patterns before you deploy them or merge them into CI.

## Why This Project Is Useful

You can use this project to:
- scan Solidity contracts for risky patterns such as `tx.origin`, `delegatecall`, `selfdestruct`, inline assembly, and low-level calls
- surface governance and compliance controls like owner privileges, pausing, whitelists, blacklists, and upgrade hooks
- generate JSON reports for internal review, audit prep, or CI pipelines
- run the scanner as a local CLI, a FastAPI service, or a containerized DevOps tool
- learn how to package a Web3 security utility with Docker, Prometheus, GitHub Actions, and Kubernetes

This is especially useful for:
- DevSecOps engineers
- Solidity teams reviewing repositories before deployment
- protocol operators building release checklists
- platform teams that want lightweight automated policy checks

## What The Scanner Does

The scanner:
- reads one Solidity file or an entire local project
- applies a clear ruleset from `config/rules.json`
- returns findings with severity, file path, line number, and guidance
- summarizes totals by severity
- exposes an API for programmatic scans
- exports JSON reports from the CLI
- exposes Prometheus metrics for scan counts and finding volume

## Safety And Scope

This repository is safe by default.

It does:
- scan Solidity source code
- generate local JSON reports
- help reviewers identify patterns that need human attention

It does not:
- send funds
- broadcast transactions
- modify your contract files
- claim to replace a manual audit

This tool is a practical screening layer, not a guarantee of contract safety.

## API Endpoints

- `GET /health`
- `GET /state`
- `GET /rules`
- `POST /scan/source`
- `POST /scan/project`
- `GET /metrics`

Example checks:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/state
curl http://localhost:8000/rules
curl http://localhost:8000/metrics
```

Scan one source file through the API:

```bash
curl -X POST http://localhost:8000/scan/source \
  -H "Content-Type: application/json" \
  -d '{
    "path": "RiskyVault.sol",
    "source": "pragma solidity ^0.7.6; contract RiskyVault { function destroy() external { selfdestruct(payable(msg.sender)); } }"
  }'
```

Scan a small project:

```bash
curl -X POST http://localhost:8000/scan/project \
  -H "Content-Type: application/json" \
  -d '{
    "project_name": "sample-project",
    "files": [
      {
        "path": "RiskyVault.sol",
        "source": "pragma solidity ^0.7.6; contract RiskyVault { function destroy() external { selfdestruct(payable(msg.sender)); } }"
      }
    ]
  }'
```

## Quick Start For Beginners (macOS / Linux)

1. Download the repository.
2. Open a terminal in the project folder.
3. Run:

```bash
chmod +x easy_start.sh
./easy_start.sh
```

After startup:
- API health: `http://localhost:8000/health`
- service state: `http://localhost:8000/state`
- Prometheus metrics: `http://localhost:8000/metrics`

## Manual Setup

### macOS / Linux

Runtime only:

```bash
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
pip3 install -r requirements.txt
python3 -m app.main
```

Development setup:

```bash
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
pip3 install -r requirements-dev.txt
python3 -m app.main
```

### Windows PowerShell

```powershell
Copy-Item .env.example .env
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -r requirements-dev.txt
py -m app.main
```

### Windows Command Prompt

```cmd
copy .env.example .env
py -m venv .venv
.\.venv\Scripts\activate.bat
py -m pip install --upgrade pip
py -m pip install -r requirements-dev.txt
py -m app.main
```

## CLI Project Scan

You can scan a local Solidity repository and write a JSON report:

```bash
python scripts/scan_project.py \
  --input /path/to/your/contracts \
  --output data/reports/scan-report.json
```

The CLI:
- walks your project recursively
- scans `.sol` files only
- skips common generated folders such as `out`, `cache`, `lib`, `.git`, and `.venv`
- writes a structured JSON report

Example using the included fixtures:

```bash
python scripts/scan_project.py \
  --input examples \
  --output data/reports/examples-report.json
```

## Docker Quick Start

1. Copy the environment file:

```bash
cp .env.example .env
```

2. Start the API and Prometheus:

```bash
docker compose up -d --build
```

3. Check the services:

```bash
docker compose ps
curl http://localhost:8000/health
```

Open:
- API: `http://localhost:8000/health`
- state: `http://localhost:8000/state`
- metrics: `http://localhost:8000/metrics`
- Prometheus: `http://localhost:9090`

Stop the stack:

```bash
docker compose down
```

## Environment Variables

Copy `.env.example` to `.env`:

```env
API_HOST=0.0.0.0
API_PORT=8000
HOST_PORT=8000
LOG_LEVEL=INFO
RULES_PATH=config/rules.json
DEFAULT_OUTPUT_DIRECTORY=data/reports
MAX_FILES_PER_SCAN=200
MAX_SOURCE_BYTES=500000
```

Meaning of each value:
- `API_HOST`: HTTP bind host
- `API_PORT`: FastAPI port
- `HOST_PORT`: host port used by Docker Compose when exposing the API container
- `LOG_LEVEL`: application log level
- `RULES_PATH`: JSON rules catalog loaded by the scanner
- `DEFAULT_OUTPUT_DIRECTORY`: directory where CLI reports are written
- `MAX_FILES_PER_SCAN`: maximum Solidity files allowed per API or CLI scan
- `MAX_SOURCE_BYTES`: maximum file size accepted for one Solidity source

## Rule Categories

The default rules look for:
- dangerous execution patterns such as `delegatecall`, `selfdestruct`, and `tx.origin`
- operational review patterns such as inline assembly and low-level calls
- time and block dependencies
- centralization and admin controls
- pause, whitelist, blacklist, KYC, and sanctions-related controls
- upgrade hooks and proxy governance signals
- outdated or missing Solidity metadata such as old pragma versions or missing SPDX headers

The rules are intentionally simple and explainable so users can understand why a finding appears.

## Included Solidity Fixtures

The repository includes example contracts in:
- `examples/safe/SafeTreasury.sol`
- `examples/risky/RiskyVault.sol`

These fixtures help you:
- understand how the scanner behaves
- run quick demos without your own codebase
- validate scanner output in tests and CI

## Scan Report Structure

A report includes:
- project name
- generation time
- number of scanned files
- findings grouped per file
- counts by severity
- contract names discovered in each file

That makes the output easy to use in:
- CI pipelines
- audit prep
- internal policy reviews
- engineering handoffs

## Project Structure

```text
app/
  config.py
  main.py
  models.py
  scanner.py
  service.py

config/
  rules.json

deploy/
  kubernetes/
    blockchain-compliance-scanner.yaml

examples/
  safe/
    SafeTreasury.sol
  risky/
    RiskyVault.sol

prometheus/
  prometheus.yml

scripts/
  scan_project.py

tests/
  conftest.py
  test_app.py
  test_scanner.py
  test_service.py

.env.example
.gitignore
Dockerfile
Makefile
docker-compose.yml
easy_start.sh
README.md
```

## Security Notes

- treat findings as review signals, not final audit conclusions
- combine this tool with manual review and proper testing
- never assume a clean scan means a contract is safe
- customize the ruleset if your team has stricter internal policies

## License

MIT. See [LICENSE](./LICENSE).
