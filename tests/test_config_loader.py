"""Tests for configuration loading."""

import os
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config_loader import load_config


def _write_yaml(content: str) -> str:
    """Write YAML content to a temp file and return the path."""
    fd, path = tempfile.mkstemp(suffix=".yaml")
    with os.fdopen(fd, "w") as fh:
        fh.write(content)
    return path


def test_load_valid_config() -> None:
    path = _write_yaml("""
dify:
  api_base: "http://localhost/console/api"
  api_key: "test-key-123"
data_source:
  type: "upload_file"
""")
    try:
        config = load_config(path)
        assert config["dify"]["api_base"] == "http://localhost/console/api"
        assert config["dify"]["api_key"] == "test-key-123"
    finally:
        os.unlink(path)


def test_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    path = _write_yaml("""
dify:
  api_base: "http://original/api"
  api_key: "original-key"
""")
    try:
        monkeypatch.setenv("DIFY_API_BASE", "http://override/api")
        monkeypatch.setenv("DIFY_API_KEY", "override-key")
        config = load_config(path)
        assert config["dify"]["api_base"] == "http://override/api"
        assert config["dify"]["api_key"] == "override-key"
    finally:
        os.unlink(path)


def test_missing_api_key_raises() -> None:
    path = _write_yaml("""
dify:
  api_base: "http://localhost/api"
""")
    try:
        with pytest.raises(ValueError, match="API key is required"):
            load_config(path)
    finally:
        os.unlink(path)


def test_missing_file_raises() -> None:
    with pytest.raises(FileNotFoundError):
        load_config("/nonexistent/config.yaml")
