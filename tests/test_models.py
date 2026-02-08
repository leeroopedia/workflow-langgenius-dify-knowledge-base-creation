"""Tests for dataset domain models."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.models.dataset import (
    ChunkingMode,
    DataSourceType,
    DocumentIndexingStatus,
    HitTestingResult,
    IndexingTechnique,
    PreProcessingRule,
    ProcessMode,
    ProcessRule,
    ProcessingRules,
    RerankingModel,
    RetrievalConfig,
    SearchMethod,
    Segmentation,
)


def test_data_source_type_values() -> None:
    assert DataSourceType.FILE.value == "upload_file"
    assert DataSourceType.NOTION.value == "notion_import"
    assert DataSourceType.WEB.value == "website_crawl"


def test_chunking_mode_values() -> None:
    assert ChunkingMode.TEXT.value == "text_model"
    assert ChunkingMode.QA.value == "qa_model"
    assert ChunkingMode.PARENT_CHILD.value == "hierarchical_model"


def test_process_mode_values() -> None:
    assert ProcessMode.GENERAL.value == "custom"
    assert ProcessMode.PARENT_CHILD.value == "hierarchical"


def test_document_indexing_status_values() -> None:
    assert DocumentIndexingStatus.WAITING.value == "waiting"
    assert DocumentIndexingStatus.COMPLETED.value == "completed"
    assert DocumentIndexingStatus.ERROR.value == "error"


def test_indexing_technique_values() -> None:
    assert IndexingTechnique.HIGH_QUALITY.value == "high_quality"
    assert IndexingTechnique.ECONOMY.value == "economy"


def test_search_method_values() -> None:
    assert SearchMethod.SEMANTIC.value == "semantic_search"
    assert SearchMethod.FULL_TEXT.value == "full_text_search"
    assert SearchMethod.HYBRID.value == "hybrid_search"
    assert SearchMethod.KEYWORD.value == "keyword_search"


def test_process_rule_to_dict() -> None:
    rule = ProcessRule(
        mode=ProcessMode.GENERAL,
        rules=ProcessingRules(
            pre_processing_rules=[
                PreProcessingRule(id="remove_extra_spaces", enabled=True),
            ],
            segmentation=Segmentation(separator="\n\n", max_tokens=500, chunk_overlap=50),
        ),
    )
    d = rule.to_dict()
    assert d["mode"] == "custom"
    assert len(d["rules"]["pre_processing_rules"]) == 1
    assert d["rules"]["segmentation"]["max_tokens"] == 500


def test_retrieval_config_to_dict() -> None:
    config = RetrievalConfig(
        search_method=SearchMethod.HYBRID,
        top_k=5,
        score_threshold_enabled=True,
        score_threshold=0.7,
        reranking_enable=True,
        reranking_model=RerankingModel(
            reranking_provider_name="cohere",
            reranking_model_name="rerank-english-v3.0",
        ),
        weights={"semantic": 0.7, "keyword": 0.3},
    )
    d = config.to_dict()
    assert d["search_method"] == "hybrid_search"
    assert d["top_k"] == 5
    assert d["score_threshold"] == 0.7
    assert d["reranking_enable"] is True
    assert d["reranking_model"]["reranking_provider_name"] == "cohere"
    assert d["weights"]["semantic"] == 0.7


def test_retrieval_config_no_weights() -> None:
    config = RetrievalConfig()
    d = config.to_dict()
    assert "weights" not in d


def test_hit_testing_result_repr() -> None:
    hit = HitTestingResult(content="Short", score=0.95, word_count=1, document_name="test.pdf")
    assert "0.9500" in repr(hit)
    assert "Short" in repr(hit)
