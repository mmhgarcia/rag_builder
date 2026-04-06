# TEMPLATE DE GENERACIÓN - Basado en Fase 6 y 7 del Documento Maestro
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_ollama import ChatOllama

class GenerationEngine:
    """
    Implementación del Razonamiento Agéntico y Grounding.
    Asegura que la respuesta sea fiel al contexto y cite fuentes.
    """
    def __init__(self, llm_model):
        self.llm = llm_model
        # Prompt optimizado para modelos pequeños (1B - 3B)
        self.system_prompt = (
            "Eres un asistente experto. Tu tarea es responder la pregunta del usuario "
            "basándote ÚNICAMENTE en el contexto proporcionado abajo.\n\n"
            "REGLAS:\n"
            "1. Si no encuentras la respuesta en el texto, di simplemente: 'Lo siento, no tengo esa información'.\n"
            "2. Sé conciso y directo.\n"
            "3. Nombra siempre la FUENTE al final.\n\n"
            "CONTEXTO RECUPERADO:\n"
            "{context}\n"
        )

    def configurar_cadena(self, retriever):
        """
        Crea la cadena de ejecución (Chain) que une recuperación y generación.
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            ("human", "{question}"),
        ])

        # Función auxiliar para formatear los documentos recuperados
        def format_docs(docs):
            if not docs:
                return "No se encontró contexto relevante."
            return "\n\n".join(
                f"--- FUENTE: {doc.metadata.get('source', 'Desconocido')} ---\n{doc.page_content}" 
                for doc in docs
            )

        # Construcción de la cadena (LCEL)
        self.rag_chain = (
            {"context": retriever | format_docs, "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )
        return self.rag_chain

    def generar_respuesta(self, pregunta: str):
        return self.rag_chain.invoke(pregunta)

    def generar_respuesta_stream(self, pregunta: str):
        """
        Generador para mostrar la respuesta palabra por palabra.
        """
        for chunk in self.rag_chain.stream(pregunta):
            yield chunk

if __name__ == "__main__":
    print("Módulo de Generación y Grounding cargado correctamente.")