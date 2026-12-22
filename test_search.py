from chatbot.document_rag import search_documents

query = "Explain client-server architecture"

results = search_documents(query)

for result in results:
    print("\nFile:", result["filename"])
    print("Page:", result["page"])
    print("Text:", result["text"])