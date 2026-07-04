# AI Doc Chatbot (Python + LangChain RAG)

A minimal CLI project for learning **RAG** (Retrieval-Augmented Generation): load documents, chunk and embed them, store vectors in Chroma, and answer questions grounded in your files with source citations.

## Architecture

### RAG overview

Index documents once, then query with retrieval-augmented generation.

![RAG overview: ingest documents into Chroma, then query with retrieved context](docs/diagrams/01-rag-overview.svg)

### Project modules

`ingest.py` and `query.py` share loaders, RAG logic, and config; vectors persist locally while embeddings and the LLM call external APIs.

![Project architecture: ingest.py, query.py, shared modules, data dirs, and APIs](docs/diagrams/02-project-architecture.svg)

### LangChain LCEL chain

The query path retrieves chunks, formats context, and prompts Groq to answer from documents only.

![LangChain LCEL RAG chain from rag.py](docs/diagrams/03-lcel-chain.svg)

### Sequence

End-to-end message flow from CLI through Chroma, Gemini embeddings, and Groq generation.

![Sequence diagram for ingest and query flows](docs/diagrams/04-sequence.svg)

## What this teaches

- **Document loading** — PDF, DOCX, and TXT into LangChain `Document` objects
- **Chunking** — `RecursiveCharacterTextSplitter` with configurable size and overlap
- **Embeddings** — Google Gemini (`gemini-embedding-001`)
- **Vector search** — top-k retrieval with Chroma
- **RAG chain** — Groq LLM answers using retrieved context only (LangChain LCEL)

## Prerequisites

- Python 3.11+
- Free API keys:
  - [Groq Console](https://console.groq.com) — LLM
  - [Google AI Studio](https://aistudio.google.com/apikey) — embeddings

## Setup

```bash
git clone <your-repo-url>
cd AI-Doc-Chatbot_Python-LLM-RAG-Langchain

python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
```

Edit `.env` and set `GROQ_API_KEY` and `GOOGLE_API_KEY`.

Optional tuning (chunk size, retrieval count, model names) lives in [`.env.example`](.env.example) — e.g. `CHUNK_SIZE` and `RETRIEVAL_K`.

## Usage

### 1. Add documents

Drop PDF, DOCX, or TXT files into `data/docs/` (a sample `sample.txt` is included). Only files directly in that folder are indexed.

### 2. Ingest

```bash
python ingest.py
python ingest.py --reset   # delete vector store and re-index
```

### 3. Query

```bash
python query.py "What is NovaDesk?"
python query.py "What is NovaDesk?" --verbose   # show retrieved chunks
```

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `GROQ_API_KEY is missing` | Copy `.env.example` to `.env` and add keys |
| `No documents found in data/docs` | Add `.pdf`, `.docx`, or `.txt` files |
| `No documents indexed` | Run `python ingest.py` first |

## Next steps

- **LangGraph** — retrieve → grade relevance → generate → check grounding
- **FastAPI** — REST API for queries
- **Web UI** — chat interface over the same RAG pipeline
