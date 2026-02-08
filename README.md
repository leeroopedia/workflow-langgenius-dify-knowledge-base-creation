# Dify Knowledge Base Creation

> Automate the end-to-end creation of a Dify Knowledge Base (RAG pipeline) — from document ingestion through chunking, embedding, and retrieval configuration.

## Overview

### What is this?

This project automates the creation of a Knowledge Base on the [Dify](https://github.com/langgenius/dify) platform. A Knowledge Base is a searchable collection of your documents that LLM-powered applications can query to provide accurate, grounded answers — a pattern known as Retrieval-Augmented Generation (RAG).

### Why use this?

Creating a Knowledge Base through the Dify web UI requires navigating through multiple screens — uploading files, configuring chunking parameters, selecting embedding models, and tuning retrieval settings. This workflow automates the entire process through the Dify console API, making it scriptable, reproducible, and easy to integrate into CI/CD or data pipelines.

### When to use this?

Use this workflow when you need to:

- Programmatically create knowledge bases from document collections
- Reproduce knowledge base configurations across environments (dev, staging, production)
- Batch-process document sets into searchable knowledge bases
- Integrate knowledge base creation into automated data pipelines

**Example use cases:**

- Upload a set of product documentation PDFs and make them searchable by a support chatbot
- Index an internal wiki for an employee Q&A agent
- Create a research knowledge base from academic papers with custom chunking

---

## Quick Start

### Prerequisites

- Python 3.10+
- A running [Dify](https://github.com/langgenius/dify) instance (self-hosted or cloud)
- A Dify console API key (Settings → API Keys in the Dify dashboard)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-langgenius-dify-knowledge-base-creation.git
cd workflow-langgenius-dify-knowledge-base-creation
pip install -r requirements.txt
```

### Basic Usage

1. Copy and edit the configuration:

```bash
cp config/default.yaml config/my_kb.yaml
# Edit config/my_kb.yaml with your Dify URL, API key, and settings
```

2. Run the pipeline:

```bash
# Using environment variables for credentials (recommended)
export DIFY_API_BASE="http://localhost/console/api"
export DIFY_API_KEY="your-api-key"

python scripts/create_knowledge_base.py \
  --config config/my_kb.yaml \
  --name "Product Documentation" \
  --files docs/guide.pdf docs/faq.txt
```

---

## Project Structure

```
workflow-langgenius-dify-knowledge-base-creation/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml              # Default pipeline configuration
├── src/
│   ├── __init__.py
│   ├── config_loader.py           # YAML config loading with env overrides
│   ├── pipeline.py                # Pipeline orchestrator (runs all 6 steps)
│   ├── client/
│   │   ├── __init__.py
│   │   └── api.py                 # Dify console API HTTP client
│   ├── models/
│   │   ├── __init__.py
│   │   └── dataset.py             # Domain models (DataSet, ProcessRule, etc.)
│   └── steps/
│       ├── __init__.py
│       ├── base.py                # Abstract step base class
│       ├── data_source.py         # Step 1: Data source selection & upload
│       ├── document_processing.py # Step 2: Chunking configuration
│       ├── indexing_method.py     # Step 3: Indexing technique selection
│       ├── embedding.py           # Step 4: Document indexing with polling
│       ├── retrieval.py           # Step 5: Retrieval config (search, rerank)
│       └── verification.py        # Step 6: Hit testing verification
├── scripts/
│   ├── create_knowledge_base.py   # Main entry point
│   ├── hit_test.py                # Standalone hit-testing tool
│   └── check_status.py            # Check document indexing status
└── tests/
    ├── __init__.py
    ├── test_models.py             # Model unit tests
    └── test_config_loader.py      # Config loading tests
```

**Why this structure?** The workflow is a sequential data-processing pipeline, so the code is organized around discrete steps (`src/steps/`) that each handle one stage of the knowledge base creation process. The API client (`src/client/`) is separated from the pipeline logic so it can be reused independently. Configuration lives in `config/` as YAML files to support multiple environments and reproducibility.

---

## Configuration

All settings are defined in a YAML config file. Environment variables `DIFY_API_BASE` and `DIFY_API_KEY` override their config-file equivalents.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `dify.api_base` | Dify console API URL | `http://localhost/console/api` |
| `dify.api_key` | Authentication token | *(required)* |
| `data_source.type` | Source type: `upload_file`, `notion_import`, `website_crawl` | `upload_file` |
| `processing.mode` | Chunking mode: `custom` or `hierarchical` | `custom` |
| `processing.rules.segmentation.max_tokens` | Maximum tokens per chunk | `500` |
| `processing.rules.segmentation.chunk_overlap` | Token overlap between chunks | `50` |
| `indexing.technique` | `high_quality` (embeddings) or `economy` (keywords) | `high_quality` |
| `indexing.doc_form` | `text_model`, `qa_model`, or `hierarchical_model` | `text_model` |
| `indexing.embedding_model` | Embedding model name (e.g., `text-embedding-3-small`) | *(server default)* |
| `retrieval.search_method` | `semantic_search`, `full_text_search`, `hybrid_search`, `keyword_search` | `hybrid_search` |
| `retrieval.top_k` | Number of chunks to retrieve | `3` |
| `retrieval.score_threshold` | Minimum similarity score | `0.5` |
| `retrieval.reranking_enable` | Enable reranking model | `false` |
| `verification.test_queries` | List of test queries to run after creation | `["What is this document about?"]` |

---

## Detailed Usage

### Pipeline Steps

The pipeline executes six steps in sequence:

1. **Data Source Selection** — Creates the dataset and uploads files (or configures Notion/web sources)
2. **Document Processing Configuration** — Builds chunking rules (segment size, overlap, preprocessing)
3. **Indexing Method Selection** — Chooses between high-quality embedding or economy keyword indexing
4. **Retrieval Configuration** — Sets search method, top-K, reranking, and score threshold
5. **Embedding & Indexing Execution** — Submits documents and polls until indexing completes
6. **Knowledge Base Verification** — Runs test queries via hit-testing API

### Scripts

**Create a knowledge base:**
```bash
python scripts/create_knowledge_base.py \
  --config config/default.yaml \
  --name "My KB" \
  --files path/to/doc1.pdf path/to/doc2.txt \
  --verbose
```

**Run hit testing against an existing knowledge base:**
```bash
python scripts/hit_test.py \
  --config config/default.yaml \
  --dataset-id abc123 \
  --query "How do I reset my password?" \
  --top-k 5
```

**Check indexing status:**
```bash
python scripts/check_status.py \
  --config config/default.yaml \
  --dataset-id abc123 \
  --batch-id batch_456
```

### Data Source Types

**File upload:**
```yaml
data_source:
  type: "upload_file"
  files:
    - /path/to/document.pdf
    - /path/to/faq.txt
```

**Notion import:**
```yaml
data_source:
  type: "notion_import"
  notion:
    workspace_id: "your-workspace-id"
    page_ids:
      - "page-id-1"
      - "page-id-2"
```

**Web crawling:**
```yaml
data_source:
  type: "website_crawl"
  website:
    provider: "firecrawl"
    urls:
      - "https://docs.example.com"
    crawl_sub_pages: true
    max_depth: 3
    limit: 50
```

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Code Style

The project uses type hints throughout and follows standard Python conventions. Run a syntax check with:

```bash
python -m py_compile src/pipeline.py
python -m py_compile src/client/api.py
```

---

## References

- [Dify GitHub Repository](https://github.com/langgenius/dify) — Source platform
- [Dify Documentation](https://docs.dify.ai) — Official documentation
- [Dify Knowledge Base Guide](https://docs.dify.ai/guides/knowledge-base) — Knowledge base concepts
- Source files referenced: `web/service/datasets.ts`, `web/models/datasets.ts`, `web/hooks/use-knowledge.ts`

---

## License

MIT
