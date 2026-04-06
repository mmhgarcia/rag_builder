import os
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.retrievers import BM25Retriever
from langchain.retrievers import EnsembleRetriever
from langchain_core.documents import Document

def test():
    pdf_path = "/home/vboxuser/labs/rag_builder/master_data/Técnicas para Elaborar Helados Naturales.pdf"
    
    # 1. Ingestion
    loader = PyMuPDFLoader(pdf_path)
    documents = loader.load()
    
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    all_chunks = []
    for doc in documents:
        chunks = splitter.split_text(doc.page_content.strip())
        for chunk in chunks:
            all_chunks.append(Document(page_content=chunk, metadata=doc.metadata))
    
    print(f"Generated {len(all_chunks)} chunks.")
    
    # 2. Vector DB
    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    vector_db = Chroma.from_documents(all_chunks, embeddings)
    base_retriever = vector_db.as_retriever(search_kwargs={"k": 5})
    
    # 3. BM25
    bm25_retriever = BM25Retriever.from_documents(all_chunks)
    bm25_retriever.k = 3
    
    # 4. Ensemble
    ensemble = EnsembleRetriever(retrievers=[base_retriever, bm25_retriever], weights=[0.7, 0.3])
    
    # 5. Test Query
    query = "Como preparar helado de vainilla?"
    results = ensemble.invoke(query)
    
    print(f"\nQuery: {query}")
    print(f"Results found: {len(results)}")
    for i, res in enumerate(results):
        print(f"\n--- Result {i+1} ---")
        print(res.page_content[:300])

if __name__ == "__main__":
    test()
