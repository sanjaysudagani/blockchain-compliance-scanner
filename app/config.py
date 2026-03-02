from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "8000"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    rules_path: Path = Path(os.getenv("RULES_PATH", "config/rules.json"))
    default_output_directory: Path = Path(
        os.getenv("DEFAULT_OUTPUT_DIRECTORY", "data/reports")
    )
    max_files_per_scan: int = int(os.getenv("MAX_FILES_PER_SCAN", "200"))
    max_source_bytes: int = int(os.getenv("MAX_SOURCE_BYTES", "500000"))


def get_settings() -> Settings:
    settings = Settings()
    settings.default_output_directory.mkdir(parents=True, exist_ok=True)
    return settings
