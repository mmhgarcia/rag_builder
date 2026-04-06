import os
from typing import List, Dict
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

class IngestionPipeline:
    """
    Implementación de las Fases 1, 2 y 3 del Documento Maestro:
    Limpieza, Metadatos y Chunking Inteligente.
    """
    def __init__(self, chunk_size=1000, chunk_overlap=200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        # Configuración de segmentación basada en tu estándar
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            is_separator_regex=False,
            separators=["\n\n", "\n", ".", " ", ""]
        )

    def procesar_archivo(self, file_path: str, metadata_extra: Dict = None) -> List:
        print(f"🔍 Iniciando limpieza técnica de: {os.path.basename(file_path)}")
        
        # 1. Carga con PyMuPDF (excelente para detectar estructuras)
        loader = PyMuPDFLoader(file_path)
        documents = loader.load()

        processed_chunks = []
        for doc in documents:
            # FASE 1: Limpieza de ruido semántico
            # (Aquí se podrían añadir regex para headers/footers específicos)
            texto_limpio = doc.page_content.strip()
            
            # FASE 2: Enriquecimiento de Metadatos (Mandatorio en tu doc)
            doc.metadata.update({
                "source": os.path.basename(file_path),
                "author": metadata_extra.get("author", "Sistema_Natuhelados") if metadata_extra else "Desconocido",
                "security_level": metadata_extra.get("security", "public") if metadata_extra else "internal",
                "processed_date": "2026-04-05"
            })
            
            # FASE 3: Chunking Inteligente
            chunks = self.splitter.split_text(texto_limpio)
            for chunk in chunks:
                # Re-empaquetamos como objeto Document de LangChain
                from langchain_core.documents import Document
                processed_chunks.append(Document(page_content=chunk, metadata=doc.metadata))

        print(f"✅ Segmentación finalizada: {len(processed_chunks)} fragmentos generados.")
        return processed_chunks

# Ejemplo de uso interno (para pruebas)
if __name__ == "__main__":
    # Esta parte no se copia al proyecto final, es solo para que pruebes el template
    pipeline = IngestionPipeline()
    print("Módulo de Ingestión cargado correctamente.")