# AGENTS.md

Instructions for AI coding agents working on this repository.

## Project overview

Minimal Python CLI for learning RAG: load PDF/DOCX/TXT, chunk and embed with Gemini, store in Chroma, answer questions with Groq using retrieved context only.

Human-facing docs and diagrams: [README.md](README.md).

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Requires `GROQ_API_KEY` and `GOOGLE_API_KEY` in `.env`. Never commit `.env`.

## Commands

```bash
# Index documents in data/docs/
python ingest.py
python ingest.py --reset

# Query (requires prior ingest)
python query.py "What is NovaDesk?"
python query.py "What is NovaDesk?" --verbose
```

After changing `CHUNK_SIZE`, `CHUNK_OVERLAP`, embedding model, or source documents, run `python ingest.py --reset`.

## Module layout

| File | Role |
|------|------|
| `config.py` | Env vars, paths, `validate_api_keys()` |
| `loaders.py` | PDF/DOCX/TXT → LangChain `Document` |
| `rag.py` | Embeddings, Chroma, LCEL RAG chain |
| `ingest.py` | CLI: load → split → index |
| `query.py` | CLI: retrieve → generate → print sources |

Keep this flat layout unless the user asks for a larger refactor.

## Code conventions

- Python 3.11+, type hints on public functions
- Config from `config.py` / `.env`, not hardcoded API keys or paths
- Use existing LangChain integrations (`langchain-groq`, `langchain-google-genai`, `langchain-chroma`)
- Minimal scope: match existing style; avoid over-engineering and unrelated changes
- RAG answers must stay grounded in retrieved context (see system prompt in `rag.py`)

## Data and git

**Commit:** source, `requirements.txt`, `.gitignore`, `.env.example`, `README.md`, `AGENTS.md`, `docs/diagrams/`, `data/docs/sample.txt`.

**Never commit:** `.env`, `.venv/`, `data/chroma_db/`, `__pycache__/`, third-party PDFs in `data/docs/` unless explicitly requested.

Only files directly in `data/docs/` are indexed (no subfolders).

## Diagrams

Architecture SVGs live in `docs/diagrams/`. When updating flows, edit SVG source and regenerate PNG if needed:

```bash
.venv/bin/pip install cairosvg
.venv/bin/python -c "
import cairosvg
from pathlib import Path
for svg in Path('docs/diagrams').glob('*.svg'):
    cairosvg.svg2png(url=str(svg), write_to=str(svg.with_suffix('.png')), output_width=920)
"
```

Use ASCII hyphens in SVG text (avoid special dash characters that break XML).

## Verification

Before finishing RAG-related changes:

1. `python -m py_compile config.py loaders.py rag.py ingest.py query.py`
2. If API keys are available: `python ingest.py` then `python query.py "What is NovaDesk?"`

No test suite yet; do not add tests unless the user asks.

## Out of scope (unless requested)

- FastAPI / web UI / LangGraph
- OCR for scanned PDFs
- Committing or pushing without explicit user request
