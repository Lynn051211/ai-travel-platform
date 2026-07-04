"""
RAG (Retrieval-Augmented Generation) for travel knowledge base.
Uses FAISS vector store + LangChain for document Q&A.
Supports PDF, TXT, DOCX files.
"""
import os
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

RAG_DIR = os.path.join(os.path.dirname(__file__), "..", "static", "rag_store")
os.makedirs(RAG_DIR, exist_ok=True)
VECTOR_STORE_PATH = os.path.join(RAG_DIR, "faiss_index")

_text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)

# Use a small local embedding model (downloads on first use)
_embeddings: HuggingFaceEmbeddings | None = None


def _get_embeddings():
    global _embeddings
    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"},
        )
    return _embeddings


def load_or_create_vectorstore() -> FAISS | None:
    """Load existing vector store or return None."""
    if os.path.exists(VECTOR_STORE_PATH):
        return FAISS.load_local(VECTOR_STORE_PATH, _get_embeddings(), allow_dangerous_deserialization=True)
    return None


def _load_docx(file_path: str) -> list[Document]:
    """Load a .docx file and return LangChain Documents."""
    from docx import Document as DocxDocument
    doc = DocxDocument(file_path)
    full_text = []
    for para in doc.paragraphs:
        if para.text.strip():
            full_text.append(para.text)
    # Also extract text from tables
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text for cell in row.cells)
            if row_text.strip():
                full_text.append(row_text)
    return [Document(page_content="\n".join(full_text), metadata={"source": file_path})]


def add_document(file_path: str, file_type: str, filename: str) -> int:
    """Index a document into the vector store. Returns number of chunks."""
    if file_type == "pdf":
        loader = PyPDFLoader(file_path)
        docs = loader.load()
    elif file_type in ("docx", "doc"):
        docs = _load_docx(file_path)
    else:
        loader = TextLoader(file_path, encoding="utf-8")
        docs = loader.load()

    chunks = _text_splitter.split_documents(docs)

    # Tag each chunk with source filename
    for c in chunks:
        c.metadata["source"] = filename

    existing = load_or_create_vectorstore()
    if existing:
        existing.add_documents(chunks)
        existing.save_local(VECTOR_STORE_PATH)
    else:
        vs = FAISS.from_documents(chunks, _get_embeddings())
        vs.save_local(VECTOR_STORE_PATH)

    return len(chunks)


def search_documents(query: str, k: int = 4) -> str:
    """Search the vector store for relevant chunks."""
    vs = load_or_create_vectorstore()
    if vs is None:
        return ""

    results = vs.similarity_search(query, k=k)
    contexts = []
    for doc in results:
        src = doc.metadata.get("source", "unknown")
        contexts.append(f"[来源: {src}]\n{doc.page_content}")
    return "\n\n---\n\n".join(contexts)
