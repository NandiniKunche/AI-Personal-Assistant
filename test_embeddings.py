from chatbot.document_rag import process_pdf, add_documents

with open("sample.pdf", "rb") as file:
    pdf_bytes = file.read()

chunks = process_pdf(pdf_bytes)

count = add_documents(chunks, "sample.pdf")

print("Chunks added:", count)
print("Embeddings stored successfully!")

def search_documents(query, top_k=3):
    if document_index.ntotal == 0:
        return []

    query_embedding = embedding_model.encode([query])
    query_embedding = np.array(query_embedding).astype("float32")

    k = min(top_k, document_index.ntotal)

    distances, indices = document_index.search(query_embedding, k)

    results = []

    for idx in indices[0]:
        if idx >= 0 and idx < len(document_metadata):
            results.append(document_metadata[idx])

    return results