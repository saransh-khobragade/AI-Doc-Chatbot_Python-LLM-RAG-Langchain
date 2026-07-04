from pathlib import Path

from docx import Document as DocxDocument
from langchain_core.documents import Document
from pypdf import PdfReader

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def _load_pdf(path: Path) -> list[Document]:
    reader = PdfReader(str(path))
    docs: list[Document] = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        if text.strip():
            docs.append(
                Document(
                    page_content=text,
                    metadata={"source": path.name, "page": i + 1},
                )
            )
    return docs


def _load_docx(path: Path) -> list[Document]:
    doc = DocxDocument(str(path))
    text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    if not text.strip():
        return []
    return [Document(page_content=text, metadata={"source": path.name, "page": 0})]


def _load_txt(path: Path) -> list[Document]:
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        return []
    return [Document(page_content=text, metadata={"source": path.name, "page": 0})]


def load_documents(docs_dir: Path) -> list[Document]:
    if not docs_dir.exists():
        docs_dir.mkdir(parents=True, exist_ok=True)

    files = sorted(
        f for f in docs_dir.iterdir() if f.is_file() and f.suffix.lower() in SUPPORTED_EXTENSIONS
    )

    if not files:
        print(f"No documents found in {docs_dir}. Add .pdf, .docx, or .txt files and try again.")
        return []

    documents: list[Document] = []
    for path in files:
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            documents.extend(_load_pdf(path))
        elif suffix == ".docx":
            documents.extend(_load_docx(path))
        elif suffix == ".txt":
            documents.extend(_load_txt(path))

    return documents
