#!/usr/bin/env python3
"""Check the indexing status of documents in a Dify Knowledge Base.

Usage:
    python scripts/check_status.py --config config/default.yaml --dataset-id <ID> --batch-id <BATCH>
    python scripts/check_status.py --config config/default.yaml --dataset-id <ID> --document-id <DOC>
    python scripts/check_status.py --help

Environment Variables:
    DIFY_API_BASE   Override the Dify API base URL from config
    DIFY_API_KEY    Override the Dify API key from config
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client.api import DifyClient
from src.config_loader import load_config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("check_status")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/default.yaml",
        help="Path to the YAML configuration file",
    )
    parser.add_argument(
        "--dataset-id",
        type=str,
        required=True,
        help="ID of the knowledge base",
    )

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--batch-id",
        type=str,
        help="Batch ID to check status for all documents in the batch",
    )
    group.add_argument(
        "--document-id",
        type=str,
        help="Single document ID to check status",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    dify_cfg = config["dify"]
    client = DifyClient(api_base=dify_cfg["api_base"], api_key=dify_cfg["api_key"])

    if args.batch_id:
        logger.info("Checking batch %s in dataset %s", args.batch_id, args.dataset_id)
        result = client.get_indexing_status_batch(args.dataset_id, args.batch_id)
        for doc in result.get("data", []):
            print(
                f"  Document {doc['id']}: {doc.get('indexing_status', 'unknown')}"
                f"  ({doc.get('completed_segments', 0)}/{doc.get('total_segments', 0)} segments)"
            )
    else:
        logger.info("Checking document %s in dataset %s", args.document_id, args.dataset_id)
        result = client.get_indexing_status(args.dataset_id, args.document_id)
        status = result.get("indexing_status", "unknown")
        completed = result.get("completed_segments", 0)
        total = result.get("total_segments", 0)
        print(f"  Status: {status}")
        print(f"  Segments: {completed}/{total}")
        if result.get("error"):
            print(f"  Error: {result['error']}")


if __name__ == "__main__":
    main()
