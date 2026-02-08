"""Load and validate pipeline configuration from YAML files."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml


def load_config(config_path: str | Path) -> dict[str, Any]:
    """Load a YAML config file and apply environment-variable overrides.

    Environment variables that take precedence:
    - ``DIFY_API_BASE`` overrides ``dify.api_base``
    - ``DIFY_API_KEY``  overrides ``dify.api_key``

    Args:
        config_path: Path to the YAML configuration file.

    Returns:
        Merged configuration dictionary.

    Raises:
        FileNotFoundError: If the config file does not exist.
    """
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    with open(path) as fh:
        config: dict[str, Any] = yaml.safe_load(fh) or {}

    # Environment overrides
    dify = config.setdefault("dify", {})
    if env_base := os.environ.get("DIFY_API_BASE"):
        dify["api_base"] = env_base
    if env_key := os.environ.get("DIFY_API_KEY"):
        dify["api_key"] = env_key

    _validate(config)
    return config


def _validate(config: dict[str, Any]) -> None:
    """Run basic validation on the loaded configuration."""
    dify = config.get("dify", {})
    if not dify.get("api_base"):
        raise ValueError(
            "Dify API base URL is required. "
            "Set dify.api_base in config or DIFY_API_BASE env var."
        )
    if not dify.get("api_key"):
        raise ValueError(
            "Dify API key is required. "
            "Set dify.api_key in config or DIFY_API_KEY env var."
        )
