from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

llm = OllamaLLM(model="llama3.2:1b")

system_prompt = (
    "Eres un asistente experto. Responde basado en el contexto.\n\n"
    "REGLA: Si no sabes, di 'Lo siento'.\n\n"
    "CONTEXTO:\n{context}\n"
)

context = """
### 3.2. Helado de Vainilla Natural 
Ingredientes: 
- 1 chaucha de vainilla 
- 250 ml de leche entera 
- 500 g de crema de leche (39% grasa) 
- 125 g de azúcar 
- 160 g de yemas 
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("human", "{question}"),
])

chain = prompt | llm | StrOutputParser()

# Test question
question = "¿Cómo se hace el helado de vainilla?"
response = chain.invoke({"context": context, "question": question})
print(f"Question: {question}\nResponse: {response}")
