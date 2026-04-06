import fitz
import os

pdf_path = "/home/vboxuser/labs/rag_builder/master_data/Técnicas para Elaborar Helados Naturales.pdf"

if not os.path.exists(pdf_path):
    print(f"File not found: {pdf_path}")
else:
    doc = fitz.open(pdf_path)
    print(f"Total pages: {len(doc)}")
    for i in range(len(doc)):
        page = doc[i]
        text = page.get_text()
        print(f"--- Page {i+1} ---")
        print(f"Text length: {len(text)}")
        print(f"Preview: {text[:200]}...")
