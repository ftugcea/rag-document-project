"""Shared Chroma store and document ingestion helpers."""

from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.document_loaders import WebBaseLoader
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

COLLECTION_NAME = "rag-chroma"
PERSIST_DIRECTORY = str(Path(__file__).parent / ".chroma")
SEED_URLS = [
    "https://lilianweng.github.io/posts/2023-06-23-agent/",
    "https://lilianweng.github.io/posts/2023-03-15-prompt-engineering/",
    "https://lilianweng.github.io/posts/2023-10-25-adv-attack-llm/",
]

text_splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
    chunk_size=250, chunk_overlap=0
)
embeddings = OpenAIEmbeddings()
vectorstore = Chroma(
    collection_name=COLLECTION_NAME,
    persist_directory=PERSIST_DIRECTORY,
    embedding_function=embeddings,
)


def _seed_store_if_empty() -> None:
    """Keep the sample knowledge base on first run, without reloading it later."""
    if vectorstore._collection.count() != 0:
        return
    try:
        docs = [doc for url in SEED_URLS for doc in WebBaseLoader(url).load()]
        chunks = text_splitter.split_documents(docs)
        if chunks:
            vectorstore.add_documents(chunks)
    except Exception as exc:
        # A network outage should not prevent users from starting the UI and
        # adding their own local documents.
        print(f"Sample documents could not be loaded: {exc}")


def _uploaded_docs():
    result = vectorstore.get(
        where={"source_type": "upload"}, include=["metadatas"]
    )
    return result.get("metadatas") or []


def has_uploaded_documents() -> bool:
    return bool(_uploaded_docs())


def list_uploaded_documents():
    """Return unique uploaded file names and their chunk counts."""
    counts = {}
    for metadata in _uploaded_docs():
        name = metadata.get("title") or "Document"
        counts[name] = counts.get(name, 0) + 1
    return [{"name": name, "chunks": count} for name, count in sorted(counts.items())]


def _extract_text(filename: str, data: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise ValueError(
                "For PDF support, run 'python -m pip install pypdf' in the active Python environment."
            ) from exc
        reader = PdfReader(BytesIO(data))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if suffix in {".txt", ".md", ".markdown"}:
        return data.decode("utf-8-sig")
    raise ValueError("Only PDF, TXT, and Markdown (.md) files are supported.")


def add_uploaded_document(filename: str, data: bytes) -> int:
    """Replace a same-named upload and add its chunks to the shared vector store."""
    text = _extract_text(filename, data).strip()
    if not text:
        raise ValueError("No readable text was found in this file.")

    source = f"upload:{filename}"
    # The installed LangChain Chroma wrapper only forwards `ids` to Chroma's
    # delete method, so resolve matching IDs first for replace-on-upload.
    existing = vectorstore.get(where={"source": source}, include=[])
    if existing["ids"]:
        vectorstore.delete(ids=existing["ids"])
    document = Document(
        page_content=text,
        metadata={
            "source": source,
            "source_type": "upload",
            "title": filename,
            "uploaded_at": datetime.now(timezone.utc).isoformat(),
        },
    )
    chunks = text_splitter.split_documents([document])
    vectorstore.add_documents(chunks)
    return len(chunks)


_seed_store_if_empty()
retriever = vectorstore.as_retriever(search_kwargs={"k": 5})
