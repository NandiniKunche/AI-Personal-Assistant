from chatbot.document_rag import process_pdf

with open("sample.pdf", "rb") as file:
    pdf_bytes = file.read()

chunks = process_pdf(pdf_bytes)

print("Total chunks:", len(chunks))

for chunk in chunks[:3]:
    print("\nPage:", chunk["page"])
    print("Text:", chunk["text"][:200])