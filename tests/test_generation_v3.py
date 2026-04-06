from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

llm = OllamaLLM(model="llama3.2:1b", temperature=0.1)

system_prompt = (
    "Basado únicamente en este texto:\n"
    "--- TEXTO ---\n{context}\n--------------\n\n"
    "Responde la pregunta. Si no encuentras nada, di que no está."
)

context = """
3.2. Helado de Vainilla Natural 
Ingredientes: 
- 1 chaucha de vainilla 
- 250 ml de leche entera 
- 500 g de crema de leche 
- 125 g de azúcar 
- 160 g de yemas 
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("human", "{question}"),
])

chain = prompt | llm | StrOutputParser()

question = "¿Cuáles son los ingredientes del helado de vainilla?"
response = chain.invoke({"context": context, "question": question})
print(f"Question: {question}\nResponse: {response}")
