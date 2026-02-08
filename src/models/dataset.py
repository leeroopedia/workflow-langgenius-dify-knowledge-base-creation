"""Domain models mirroring Dify's dataset / knowledge-base types.

These dataclasses match the TypeScript types defined in
``web/models/datasets.ts`` from the Dify source repository.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


# -- enumerations ----------------------------------------------------------

class DataSourceType(str, Enum):
    """How documents are ingested into a knowledge base."""

    FILE = "upload_file"
    NOTION = "notion_import"
    WEB = "website_crawl"


class ChunkingMode(str, Enum):
    """Document chunking strategy."""

    TEXT = "text_model"
    QA = "qa_model"
    PARENT_CHILD = "hierarchical_model"


class ProcessMode(str, Enum):
    """Processing rule mode."""

    GENERAL = "custom"
    PARENT_CHILD = "hierarchical"


class DocumentIndexingStatus(str, Enum):
    """Lifecycle states of a document during indexing."""

    WAITING = "waiting"
    PARSING = "parsing"
    CLEANING = "cleaning"
    SPLITTING = "splitting"
    INDEXING = "indexing"
    PAUSED = "paused"
    ERROR = "error"
    COMPLETED = "completed"


class SearchMethod(str, Enum):
    """Supported retrieval methods."""

    SEMANTIC = "semantic_search"
    FULL_TEXT = "full_text_search"
    HYBRID = "hybrid_search"
    KEYWORD = "keyword_search"


class IndexingTechnique(str, Enum):
    """Indexing quality level."""

    HIGH_QUALITY = "high_quality"
    ECONOMY = "economy"


# -- dataclasses -----------------------------------------------------------

@dataclass
class PreProcessingRule:
    """A single preprocessing toggle (e.g. remove extra spaces)."""

    id: str
    enabled: bool = True


@dataclass
class Segmentation:
    """Chunking parameters."""

    separator: str = "\n\n"
    max_tokens: int = 500
    chunk_overlap: int = 50


@dataclass
class ProcessingRules:
    """Full set of document processing rules."""

    pre_processing_rules: list[PreProcessingRule] = field(default_factory=list)
    segmentation: Segmentation = field(default_factory=Segmentation)
    parent_mode: str = "paragraph"
    subchunk_segmentation: Segmentation = field(default_factory=Segmentation)


@dataclass
class ProcessRule:
    """Top-level process rule container."""

    mode: ProcessMode = ProcessMode.GENERAL
    rules: ProcessingRules = field(default_factory=ProcessingRules)

    def to_dict(self) -> dict[str, Any]:
        return {
            "mode": self.mode.value,
            "rules": {
                "pre_processing_rules": [
                    {"id": r.id, "enabled": r.enabled}
                    for r in self.rules.pre_processing_rules
                ],
                "segmentation": {
                    "separator": self.rules.segmentation.separator,
                    "max_tokens": self.rules.segmentation.max_tokens,
                    "chunk_overlap": self.rules.segmentation.chunk_overlap,
                },
            },
        }


@dataclass
class RerankingModel:
    """Reranking model reference."""

    reranking_provider_name: str = ""
    reranking_model_name: str = ""


@dataclass
class RetrievalConfig:
    """Controls how chunks are retrieved at query time.

    Mirrors the ``RetrievalConfig`` type from ``web/types/app.ts``.
    """

    search_method: SearchMethod = SearchMethod.HYBRID
    top_k: int = 3
    score_threshold_enabled: bool = False
    score_threshold: float = 0.5
    reranking_enable: bool = False
    reranking_model: RerankingModel = field(default_factory=RerankingModel)
    weights: dict[str, float] | None = None

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "search_method": self.search_method.value,
            "top_k": self.top_k,
            "score_threshold_enabled": self.score_threshold_enabled,
            "score_threshold": self.score_threshold,
            "reranking_enable": self.reranking_enable,
            "reranking_model": {
                "reranking_provider_name": self.reranking_model.reranking_provider_name,
                "reranking_model_name": self.reranking_model.reranking_model_name,
            },
        }
        if self.weights:
            result["weights"] = self.weights
        return result


@dataclass
class IndexingEstimate:
    """Token and segment estimates returned before indexing starts."""

    tokens: int = 0
    total_price: float = 0.0
    currency: str = "USD"
    total_segments: int = 0


@dataclass
class HitTestingResult:
    """A single chunk match from hit testing."""

    content: str = ""
    score: float = 0.0
    word_count: int = 0
    document_name: str = ""

    def __repr__(self) -> str:
        preview = self.content[:80] + "..." if len(self.content) > 80 else self.content
        return f"HitTestingResult(score={self.score:.4f}, preview={preview!r})"
