#!/usr/bin/env python3
"""Run hit testing against an existing Dify Knowledge Base.

Useful for verifying retrieval quality after creating a knowledge base
or after changing retrieval configuration.

Usage:
    python scripts/hit_test.py --config config/default.yaml --dataset-id <ID> --query "your question"
    python scripts/hit_test.py --help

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
from src.models.dataset import RetrievalConfig, RerankingModel, SearchMethod

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("hit_test")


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
        help="ID of the knowledge base to test against",
    )
    parser.add_argument(
        "--query",
        type=str,
        required=True,
        help="Test query to run",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=None,
        help="Override the top_k retrieval parameter",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable debug-level logging",
    )
    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    config = load_config(args.config)
    dify_cfg = config["dify"]
    client = DifyClient(api_base=dify_cfg["api_base"], api_key=dify_cfg["api_key"])

    # Build retrieval config from YAML
    ret_cfg = config.get("retrieval", {})
    reranking_cfg = ret_cfg.get("reranking_model", {})
    retrieval = RetrievalConfig(
        search_method=SearchMethod(ret_cfg.get("search_method", "hybrid_search")),
        top_k=args.top_k or ret_cfg.get("top_k", 3),
        score_threshold_enabled=ret_cfg.get("score_threshold_enabled", False),
        score_threshold=ret_cfg.get("score_threshold", 0.5),
        reranking_enable=ret_cfg.get("reranking_enable", False),
        reranking_model=RerankingModel(
            reranking_provider_name=reranking_cfg.get("reranking_provider_name", ""),
            reranking_model_name=reranking_cfg.get("reranking_model_name", ""),
        ),
    )

    logger.info("Testing dataset %s with query: %r", args.dataset_id, args.query)
    response = client.hit_testing(args.dataset_id, args.query, retrieval.to_dict())

    records = response.get("records", [])
    logger.info("Found %d matching chunk(s):", len(records))
    for i, record in enumerate(records, 1):
        segment = record.get("segment") or record.get("content", {})
        score = record.get("score", 0.0)
        content = segment.get("content", "")
        doc_name = segment.get("document", {}).get("name", "unknown")
        print(f"\n--- Result {i} (score: {score:.4f}, source: {doc_name}) ---")
        print(content[:500])

    if not records:
        logger.warning("No results. Check that the knowledge base is indexed and the query is relevant.")


if __name__ == "__main__":
    main()
