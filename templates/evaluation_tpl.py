# TEMPLATE DE EVALUACIÓN - Basado en Fase 8 del Documento Maestro (RAGAS)
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevance
from datasets import Dataset

class RAGEvaluator:
    """
    Implementa la medición de Faithfulness y Relevancia 
    para asegurar un ciclo de mejora continua.
    """
    def __init__(self, respuestas_generadas: list, contextos_recuperados: list, preguntas: list):
        self.data = {
            "question": preguntas,
            "answer": respuestas_generadas,
            "contexts": contextos_recuperados,
        }

    def ejecutar_auditoria(self):
        print("📊 Iniciando evaluación de calidad con RAGAS...")
        dataset = Dataset.from_dict(self.data)
        
        # Medimos fidelidad (no alucinación) y relevancia
        resultado = evaluate(
            dataset,
            metrics=[faithfulness, answer_relevance]
        )
        
        print(f"✅ Evaluación completada: {resultado}")
        return resultado

if __name__ == "__main__":
    print("Módulo de Evaluación RAGAS cargado correctamente.")