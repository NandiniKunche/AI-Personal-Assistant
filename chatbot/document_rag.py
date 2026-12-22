
import fitz


def extract_pdf_pages(pdf_bytes):
    """
    Extract text from every page of an uploaded PDF.
    Returns page-wise text with page numbers.
    """

    pages = []

    pdf = fitz.open(
        stream=pdf_bytes,
        filetype="pdf"
    )

    try:
        for page_number, page in enumerate(pdf, start=1):

            text = page.get_text("text").strip()

            if text:
                pages.append({
                    "page": page_number,
                    "text": text
                })
    finally:
        pdf.close()

    return pages


def chunk_text(text, chunk_size=800, overlap=100):
    """
    Divide text into smaller overlapping chunks.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    words = text.split()

    chunks = []
    start = 0

    while start < len(words):

        end = min(start + chunk_size, len(words))

        chunk = " ".join(words[start:end])

        chunks.append(chunk)

        if end == len(words):
            break

        start = end - overlap

    return chunks


def process_pdf(pdf_bytes):
    """
    Extract PDF text and generate chunks
    while preserving page numbers.
    """

    pages = extract_pdf_pages(pdf_bytes)

    document_chunks = []

    for page_data in pages:

        chunks = chunk_text(page_data["text"])

        for chunk in chunks:

            document_chunks.append({
                "text": chunk,
                "page": page_data["page"]
            })

    return document_chunks


import os
import pickle
import faiss
import numpy as np

from chatbot.memory import embedding_model

# Separate storage for PDF documents
DOCUMENT_FOLDER = "document_store"
INDEX_FILE = os.path.join(DOCUMENT_FOLDER, "document_index.bin")
METADATA_FILE = os.path.join(DOCUMENT_FOLDER, "document_metadata.pkl")

os.makedirs(DOCUMENT_FOLDER, exist_ok=True)

dimension = 384

# Create or load document index
if os.path.exists(INDEX_FILE):
    document_index = faiss.read_index(INDEX_FILE)
else:
    document_index = faiss.IndexFlatL2(dimension)

# Load saved document information
if os.path.exists(METADATA_FILE):
    with open(METADATA_FILE, "rb") as f:
        document_metadata = pickle.load(f)
else:
    document_metadata = []


def add_documents(document_chunks, filename):
    global document_index, document_metadata

    if not document_chunks:
        return 0

    texts = [chunk["text"] for chunk in document_chunks]

    embeddings = embedding_model.encode(texts)
    embeddings = np.array(embeddings).astype("float32")

    document_index.add(embeddings)

    for chunk in document_chunks:
        document_metadata.append({
            "text": chunk["text"],
            "page": chunk["page"],
            "filename": filename
        })

    faiss.write_index(document_index, INDEX_FILE)

    with open(METADATA_FILE, "wb") as f:
        pickle.dump(document_metadata, f)

    return len(document_chunks)


def search_documents(query, top_k=3):
    if document_index.ntotal == 0:
        return []

    query_embedding = embedding_model.encode([query])
    query_embedding = np.array(query_embedding).astype("float32")

    k = min(top_k, document_index.ntotal)

    distances, indices = document_index.search(query_embedding, k)

    results = []

    for idx in indices[0]:
        if 0 <= idx < len(document_metadata):
            results.append(document_metadata[idx])

    return results