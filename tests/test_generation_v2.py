from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

llm = OllamaLLM(model="llama3.2:1b", temperature=0)

system_prompt = (
    "Usa el contexto proporcionado para responder.\n\n"
    "REGLA: Si la respuesta está en el texto, dímela. Si no está en absoluto, di 'Lo siento, no lo encuentro en el archivo'.\n\n"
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

question = "¿Cómo se hace el helado de vainilla?"
response = chain.invoke({"context": context, "question": question})
print(f"Question: {question}\nResponse: {response}")
