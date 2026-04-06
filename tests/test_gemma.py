from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

llm = OllamaLLM(model="gemma2:2b", temperature=0)

system_prompt = (
    "Usa el contexto para responder.\n\n"
    "REGLA: Si no lo sabes, di 'Lo siento'.\n\n"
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

question = "¿Qué ingredientes lleva el helado de vainilla?"
response = chain.invoke({"context": context, "question": question})
print(f"Question: {question}\nResponse: {response}")
