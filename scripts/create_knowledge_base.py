#!/usr/bin/env python3
"""Create a Dify Knowledge Base from configuration.

This is the main entry point for the knowledge-base creation pipeline.
It reads a YAML config file, connects to the Dify API, and runs all
six pipeline steps in sequence.

Usage:
    python scripts/create_knowledge_base.py --config config/default.yaml --name "My KB"
    python scripts/create_knowledge_base.py --help

Environment Variables:
    DIFY_API_BASE   Override the Dify API base URL from config
    DIFY_API_KEY    Override the Dify API key from config
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

# Allow running from the repo root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client.api import DifyClient
from src.config_loader import load_config
from src.pipeline import KnowledgeBasePipeline

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("create_knowledge_base")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/default.yaml",
        help="Path to the YAML configuration file (default: config/default.yaml)",
    )
    parser.add_argument(
        "--name",
        type=str,
        default="My Knowledge Base",
        help="Name for the new knowledge base",
    )
    parser.add_argument(
        "--files",
        nargs="*",
        help="Override data_source.files with these file paths",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable debug-level logging",
    )
    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Load config
    config = load_config(args.config)

    # Override files from CLI if provided
    if args.files:
        config.setdefault("data_source", {})["type"] = "upload_file"
        config["data_source"]["files"] = args.files

    # Build client
    dify_cfg = config["dify"]
    client = DifyClient(
        api_base=dify_cfg["api_base"],
        api_key=dify_cfg["api_key"],
    )
    logger.info("Connected to Dify at %s", dify_cfg["api_base"])

    # Run the pipeline
    pipeline = KnowledgeBasePipeline(
        client=client,
        config=config,
        dataset_name=args.name,
    )
    logger.info("Starting pipeline: %s", pipeline)
    context = pipeline.run()

    # Summary
    dataset_id = context.get("dataset_id", "unknown")
    logger.info("Done! Knowledge base ID: %s", dataset_id)
    logger.info(
        "View it at: %s/datasets/%s",
        dify_cfg["api_base"].replace("/console/api", ""),
        dataset_id,
    )


if __name__ == "__main__":
    main()
