from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def load_dependencies():
    root = Path(__file__).resolve().parents[1]
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    from app.config import get_settings
    from app.scanner import load_rules
    from app.service import scan_path

    return get_settings, load_rules, scan_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scan a Solidity project and write a JSON compliance report."
    )
    parser.add_argument(
        "--input", required=True, help="Path to the Solidity project directory."
    )
    parser.add_argument("--output", required=True, help="Path to the JSON report file.")
    parser.add_argument(
        "--project-name",
        default="local-project",
        help="Project name stored in the output report.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    get_settings, load_rules, scan_path = load_dependencies()
    settings = get_settings()
    rules = load_rules(settings.rules_path)

    result = scan_path(
        project_root=Path(args.input),
        project_name=args.project_name,
        rules=rules,
        max_files_per_scan=settings.max_files_per_scan,
        max_source_bytes=settings.max_source_bytes,
    )

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(result.model_dump(), handle, indent=2)
        handle.write("\n")

    print(
        f"Scanned {result.summary.scanned_files} files with {result.summary.total_findings} findings."
    )
    print(f"Wrote report to {output_path}")


if __name__ == "__main__":
    main()
